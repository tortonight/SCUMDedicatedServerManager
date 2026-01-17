"""
Server Query - Query SCUM server for player info
Uses Steam A2S Query Protocol
"""
import socket
import struct
import threading
import time
from typing import Optional, Callable, List, Dict
from dataclasses import dataclass


@dataclass
class PlayerInfo:
    """Player information"""
    name: str
    score: int
    duration: float  # seconds


@dataclass
class ServerInfo:
    """Server information from query"""
    name: str
    map: str
    game: str
    players: int
    max_players: int
    bots: int
    server_type: str
    os: str
    password: bool
    vac: bool


class ServerQuery:
    """
    Query SCUM server using Steam A2S protocol
    """
    
    A2S_INFO = b'\xFF\xFF\xFF\xFF\x54Source Engine Query\x00'
    A2S_PLAYER = b'\xFF\xFF\xFF\xFF\x55'
    A2S_RULES = b'\xFF\xFF\xFF\xFF\x56'
    
    def __init__(self, host: str = "127.0.0.1", port: int = 27015, timeout: float = 5.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        self._socket: Optional[socket.socket] = None
        
        # Cached data
        self._server_info: Optional[ServerInfo] = None
        self._players: List[PlayerInfo] = []
        self._last_query = 0
        self._query_interval = 10  # seconds
        
        # Callbacks
        self._info_callbacks: List[Callable[[ServerInfo], None]] = []
        self._players_callbacks: List[Callable[[List[PlayerInfo]], None]] = []
        
        # Auto-refresh thread
        self._running = False
        self._refresh_thread: Optional[threading.Thread] = None
    
    def add_info_callback(self, callback: Callable[[ServerInfo], None]):
        """Add callback for server info updates"""
        self._info_callbacks.append(callback)
    
    def add_players_callback(self, callback: Callable[[List[PlayerInfo]], None]):
        """Add callback for player list updates"""
        self._players_callbacks.append(callback)
    
    def _notify_info(self, info: ServerInfo):
        """Notify info callbacks"""
        for callback in self._info_callbacks:
            try:
                callback(info)
            except Exception:
                pass
    
    def _notify_players(self, players: List[PlayerInfo]):
        """Notify players callbacks"""
        for callback in self._players_callbacks:
            try:
                callback(players)
            except Exception:
                pass
    
    def start_auto_refresh(self, interval: float = 10.0):
        """Start auto-refresh thread"""
        if self._running:
            return
        
        self._query_interval = interval
        self._running = True
        self._refresh_thread = threading.Thread(target=self._refresh_loop, daemon=True)
        self._refresh_thread.start()
    
    def stop_auto_refresh(self):
        """Stop auto-refresh thread"""
        self._running = False
        if self._refresh_thread:
            self._refresh_thread.join(timeout=5)
    
    def _refresh_loop(self):
        """Auto-refresh loop"""
        while self._running:
            try:
                self.query_info()
                self.query_players()
            except Exception:
                pass
            
            time.sleep(self._query_interval)
    
    def _create_socket(self) -> socket.socket:
        """Create UDP socket"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(self.timeout)
        return sock
    
    def _send_query(self, request: bytes) -> Optional[bytes]:
        """Send query and receive response"""
        try:
            sock = self._create_socket()
            sock.sendto(request, (self.host, self.port))
            response, _ = sock.recvfrom(4096)
            sock.close()
            return response
        except (socket.timeout, socket.error, OSError):
            return None
    
    def query_info(self) -> Optional[ServerInfo]:
        """Query server info"""
        response = self._send_query(self.A2S_INFO)
        
        if not response:
            return None
        
        try:
            # Skip header
            if response[:4] != b'\xFF\xFF\xFF\xFF':
                return None
            
            # Check for challenge
            if response[4:5] == b'\x41':
                # Need to respond to challenge
                challenge = response[5:9]
                response = self._send_query(self.A2S_INFO + challenge)
                if not response:
                    return None
            
            if response[4:5] != b'\x49':
                return None
            
            data = response[5:]
            offset = 0
            
            # Protocol
            protocol = data[offset]
            offset += 1
            
            # Server name
            name_end = data.find(b'\x00', offset)
            name = data[offset:name_end].decode('utf-8', errors='ignore')
            offset = name_end + 1
            
            # Map
            map_end = data.find(b'\x00', offset)
            map_name = data[offset:map_end].decode('utf-8', errors='ignore')
            offset = map_end + 1
            
            # Folder
            folder_end = data.find(b'\x00', offset)
            offset = folder_end + 1
            
            # Game
            game_end = data.find(b'\x00', offset)
            game = data[offset:game_end].decode('utf-8', errors='ignore')
            offset = game_end + 1
            
            # App ID
            offset += 2
            
            # Players
            players = data[offset]
            offset += 1
            
            # Max players
            max_players = data[offset]
            offset += 1
            
            # Bots
            bots = data[offset]
            offset += 1
            
            # Server type
            server_type = chr(data[offset])
            offset += 1
            
            # OS
            os_type = chr(data[offset])
            offset += 1
            
            # Password
            password = bool(data[offset])
            offset += 1
            
            # VAC
            vac = bool(data[offset])
            
            info = ServerInfo(
                name=name,
                map=map_name,
                game=game,
                players=players,
                max_players=max_players,
                bots=bots,
                server_type=server_type,
                os=os_type,
                password=password,
                vac=vac
            )
            
            self._server_info = info
            self._notify_info(info)
            
            return info
            
        except (IndexError, struct.error):
            return None
    
    def query_players(self) -> List[PlayerInfo]:
        """Query player list"""
        # First, get challenge
        response = self._send_query(self.A2S_PLAYER + b'\xFF\xFF\xFF\xFF')
        
        if not response:
            return []
        
        try:
            # Check for challenge response
            if response[4:5] == b'\x41':
                challenge = response[5:9]
                response = self._send_query(self.A2S_PLAYER + challenge)
                if not response:
                    return []
            
            if response[4:5] != b'\x44':
                return []
            
            data = response[5:]
            offset = 0
            
            # Number of players
            num_players = data[offset]
            offset += 1
            
            players = []
            
            for _ in range(num_players):
                # Index
                offset += 1
                
                # Name
                name_end = data.find(b'\x00', offset)
                name = data[offset:name_end].decode('utf-8', errors='ignore')
                offset = name_end + 1
                
                # Score
                score = struct.unpack('<l', data[offset:offset+4])[0]
                offset += 4
                
                # Duration
                duration = struct.unpack('<f', data[offset:offset+4])[0]
                offset += 4
                
                if name:  # Skip empty names
                    players.append(PlayerInfo(name=name, score=score, duration=duration))
            
            self._players = players
            self._notify_players(players)
            
            return players
            
        except (IndexError, struct.error):
            return []
    
    @property
    def server_info(self) -> Optional[ServerInfo]:
        """Get cached server info"""
        return self._server_info
    
    @property
    def players(self) -> List[PlayerInfo]:
        """Get cached player list"""
        return self._players
    
    @property
    def player_count(self) -> int:
        """Get current player count"""
        if self._server_info:
            return self._server_info.players
        return 0
    
    @property
    def max_players(self) -> int:
        """Get max players"""
        if self._server_info:
            return self._server_info.max_players
        return 64


class MockServerQuery:
    """Mock server query for testing/demo"""
    
    def __init__(self):
        self.player_count = 0
        self.max_players = 64
        self._players: List[Dict] = []
        self._info_callbacks = []
        self._players_callbacks = []
    
    def add_info_callback(self, callback):
        self._info_callbacks.append(callback)
    
    def add_players_callback(self, callback):
        self._players_callbacks.append(callback)
    
    def set_player_count(self, count: int):
        """Set mock player count"""
        self.player_count = count
        
        info = ServerInfo(
            name="SCUM Server",
            map="Main",
            game="SCUM",
            players=count,
            max_players=self.max_players,
            bots=0,
            server_type="d",
            os="w",
            password=False,
            vac=True
        )
        
        for callback in self._info_callbacks:
            try:
                callback(info)
            except Exception:
                pass
    
    def start_auto_refresh(self, interval: float = 10.0):
        pass
    
    def stop_auto_refresh(self):
        pass
