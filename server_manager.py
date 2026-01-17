"""
SCUM Server Manager - Handle server process and configuration
"""
import os
import subprocess
import threading
import time
import signal
from pathlib import Path
from typing import Callable, Optional, List
from datetime import datetime

import psutil

from config import AppConfig, DEFAULT_SERVER_CONFIG


class ServerProcess:
    """Manages the SCUM server process"""
    
    def __init__(self, server_path: str, config: AppConfig):
        self.server_path = Path(server_path)
        self.config = config
        self._process: Optional[subprocess.Popen] = None
        self._monitor_thread: Optional[threading.Thread] = None
        self._running = False
        self._status_callbacks: List[Callable[[str, dict], None]] = []
        self._output_callbacks: List[Callable[[str], None]] = []
        self._start_time: Optional[datetime] = None
        self._server_pid: Optional[int] = None
    
    @property
    def server_exe(self) -> Path:
        """Get server executable path"""
        return self.server_path / "SCUM" / "Binaries" / "Win64" / "SCUMServer.exe"
    
    @property
    def is_running(self) -> bool:
        """Check if server is currently running"""
        # Check if server process exists by name
        server_name = "scumserver"
        try:
            for proc in psutil.process_iter(['name']):
                if proc.info['name'] and server_name in proc.info['name'].lower():
                    self._running = True
                    return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
        
        self._running = False
        return False
    
    @property
    def uptime(self) -> Optional[str]:
        """Get server uptime as formatted string"""
        if not self.is_running or self._start_time is None:
            return None
        
        delta = datetime.now() - self._start_time
        hours, remainder = divmod(int(delta.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)
        
        if hours > 0:
            return f"{hours}h {minutes}m {seconds}s"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"
    
    def add_status_callback(self, callback: Callable[[str, dict], None]):
        """Add callback for status updates"""
        self._status_callbacks.append(callback)
    
    def add_output_callback(self, callback: Callable[[str], None]):
        """Add callback for console output"""
        self._output_callbacks.append(callback)
    
    def remove_status_callback(self, callback: Callable[[str, dict], None]):
        """Remove status callback"""
        if callback in self._status_callbacks:
            self._status_callbacks.remove(callback)
    
    def remove_output_callback(self, callback: Callable[[str], None]):
        """Remove output callback"""
        if callback in self._output_callbacks:
            self._output_callbacks.remove(callback)
    
    def _notify_status(self, status: str, data: dict = None):
        """Notify all status callbacks"""
        data = data or {}
        data["uptime"] = self.uptime
        for callback in self._status_callbacks:
            try:
                callback(status, data)
            except Exception:
                pass
    
    def _notify_output(self, text: str):
        """Notify all output callbacks"""
        for callback in self._output_callbacks:
            try:
                callback(text)
            except Exception:
                pass
    
    def build_launch_args(self) -> List[str]:
        """Build server launch arguments from config"""
        settings = self.config.get("server_settings", DEFAULT_SERVER_CONFIG)
        
        args = []
        
        # Log first
        args.append("-log")
        
        # Ports
        args.append(f'-port={settings.get("server_port", 7777)}')
        args.append(f'-queryPort={settings.get("query_port", 27015)}')
        
        # Max players
        args.append(f'-MaxPlayers={settings.get("max_players", 64)}')
        
        return args
    
    def start(self) -> bool:
        """Start the server"""
        if self.is_running:
            self._notify_output("[Manager] Server is already running")
            return False
        
        if not self.server_exe.exists():
            self._notify_output(f"[Manager] Server executable not found: {self.server_exe}")
            self._notify_status("error", {"message": "Server not installed"})
            return False
        
        try:
            args = self.build_launch_args()
            args_str = " ".join(args)
            
            # Use Windows 'start' command: start SCUMServer.exe -log -port=7777 -queryPort=27015 -MaxPlayers=64
            cmd = f'start "" "{self.server_exe}" {args_str}'
            
            self._notify_output(f"[Manager] Starting server...")
            self._notify_output(f"[Manager] Command: start {self.server_exe.name} {args_str}")
            
            # Start process using shell command
            self._process = subprocess.Popen(
                cmd,
                shell=True,
                cwd=str(self.server_exe.parent),
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
            )
            
            self._running = True
            self._start_time = datetime.now()
            
            # Start monitoring thread
            self._monitor_thread = threading.Thread(target=self._monitor_process, daemon=True)
            self._monitor_thread.start()
            
            self._notify_status("running", {"pid": self._process.pid})
            self._notify_output(f"[Manager] Server started!")
            self._notify_output(f"[Manager] Server console is in a separate window")
            
            return True
            
        except Exception as e:
            self._notify_output(f"[Manager] Failed to start server: {str(e)}")
            self._notify_status("error", {"message": str(e)})
            return False
    
    def stop(self, force: bool = False) -> bool:
        """Stop the server"""
        if not self.is_running:
            self._notify_output("[Manager] Server is not running")
            return False
        
        try:
            self._notify_output("[Manager] Stopping server...")
            
            # Find and kill server process by name
            server_name = self.server_exe.name.lower()
            killed = False
            
            for proc in psutil.process_iter(['name', 'pid']):
                try:
                    if proc.info['name'] and server_name in proc.info['name'].lower():
                        if force:
                            proc.kill()
                        else:
                            proc.terminate()
                            proc.wait(timeout=30)
                        killed = True
                        self._notify_output(f"[Manager] Killed process: {proc.info['name']} (PID: {proc.info['pid']})")
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired) as e:
                    # Force kill if terminate didn't work
                    try:
                        proc.kill()
                        killed = True
                    except:
                        pass
            
            self._running = False
            self._process = None
            self._start_time = None
            self._server_pid = None
            
            self._notify_status("stopped", {})
            self._notify_output("[Manager] Server stopped")
            
            return killed
            
        except Exception as e:
            self._notify_output(f"[Manager] Failed to stop server: {str(e)}")
            return False
    
    def restart(self) -> bool:
        """Restart the server"""
        self._notify_output("[Manager] Restarting server...")
        
        if self.is_running:
            if not self.stop():
                return False
            time.sleep(2)  # Wait a bit before starting
        
        return self.start()
    
    def send_command(self, command: str) -> bool:
        """Send a command to the server console (not supported with start command)"""
        if not self.is_running:
            self._notify_output("[Manager] Cannot send command - server is not running")
            return False
        
        self._notify_output(f"[Manager] Command sending not supported - use RCON instead")
        return False
    
    def _monitor_process(self):
        """Monitor server process"""
        try:
            # Wait a moment for server to start
            time.sleep(2)
            
            # Find the actual server process by name
            server_name = self.server_exe.name.lower()
            
            while self._running:
                # Check if server process is still running
                server_found = False
                try:
                    for proc in psutil.process_iter(['name', 'pid']):
                        if proc.info['name'] and server_name in proc.info['name'].lower():
                            server_found = True
                            self._server_pid = proc.info['pid']
                            break
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
                
                if not server_found and self._running:
                    self._running = False
                    self._notify_output(f"[Manager] Server process ended")
                    self._notify_status("stopped", {})
                    self._start_time = None
                    break
                
                time.sleep(5)  # Check every 5 seconds
                
        except Exception as e:
            self._notify_output(f"[Manager] Monitor error: {str(e)}")
    
    def get_system_stats(self) -> dict:
        """Get system and server statistics"""
        stats = {
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "memory_used_gb": psutil.virtual_memory().used / (1024 ** 3),
            "memory_total_gb": psutil.virtual_memory().total / (1024 ** 3),
            "server_cpu": 0,
            "server_memory_mb": 0,
        }
        
        # Find SCUM server process by name
        if self.is_running:
            server_name = "scumserver"
            try:
                for proc in psutil.process_iter(['name', 'pid']):
                    try:
                        if proc.info['name'] and server_name in proc.info['name'].lower():
                            # Get process object
                            p = psutil.Process(proc.info['pid'])
                            
                            # Get CPU percent (non-blocking, interval=0 for immediate)
                            cpu = p.cpu_percent(interval=0.1)
                            
                            # Get memory in MB
                            mem = p.memory_info().rss / (1024 ** 2)
                            
                            stats["server_cpu"] = cpu
                            stats["server_memory_mb"] = mem
                            break
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                        continue
            except Exception:
                pass
        
        return stats


class ServerConfigManager:
    """Manages SCUM server configuration files"""
    
    def __init__(self, server_path: str):
        self.server_path = Path(server_path)
    
    @property
    def config_dir(self) -> Path:
        """Get server config directory"""
        return self.server_path / "SCUM" / "Saved" / "Config" / "WindowsServer"
    
    @property
    def game_ini(self) -> Path:
        """Get Game.ini path"""
        return self.config_dir / "Game.ini"
    
    @property
    def engine_ini(self) -> Path:
        """Get Engine.ini path"""
        return self.config_dir / "Engine.ini"
    
    @property
    def server_settings_ini(self) -> Path:
        """Get ServerSettings.ini path"""
        return self.config_dir / "ServerSettings.ini"
    
    def ensure_config_dir(self):
        """Ensure config directory exists"""
        self.config_dir.mkdir(parents=True, exist_ok=True)
    
    def read_ini_file(self, file_path: Path) -> dict:
        """Read INI file and return as dict"""
        config = {}
        current_section = "DEFAULT"
        
        if not file_path.exists():
            return config
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    
                    if not line or line.startswith(";") or line.startswith("#"):
                        continue
                    
                    if line.startswith("[") and line.endswith("]"):
                        current_section = line[1:-1]
                        if current_section not in config:
                            config[current_section] = {}
                    elif "=" in line:
                        key, value = line.split("=", 1)
                        if current_section not in config:
                            config[current_section] = {}
                        config[current_section][key.strip()] = value.strip()
        except Exception:
            pass
        
        return config
    
    def write_ini_file(self, file_path: Path, config: dict):
        """Write config dict to INI file"""
        self.ensure_config_dir()
        
        lines = []
        for section, values in config.items():
            lines.append(f"[{section}]")
            for key, value in values.items():
                lines.append(f"{key}={value}")
            lines.append("")
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
    
    def get_game_config(self) -> dict:
        """Get game configuration"""
        return self.read_ini_file(self.game_ini)
    
    def save_game_config(self, config: dict):
        """Save game configuration"""
        self.write_ini_file(self.game_ini, config)
    
    def get_server_settings(self) -> dict:
        """Get server settings"""
        return self.read_ini_file(self.server_settings_ini)
    
    def save_server_settings(self, config: dict):
        """Save server settings"""
        self.write_ini_file(self.server_settings_ini, config)


class BackupManager:
    """Manages server backups"""
    
    def __init__(self, server_path: str, backup_path: str):
        self.server_path = Path(server_path)
        self.backup_path = Path(backup_path)
    
    @property
    def saves_dir(self) -> Path:
        """Get saves directory"""
        return self.server_path / "SCUM" / "Saved"
    
    def create_backup(self, progress_callback: Optional[Callable[[str, int], None]] = None) -> Optional[str]:
        """Create a backup of server saves"""
        import shutil
        from datetime import datetime
        
        if not self.saves_dir.exists():
            return None
        
        try:
            self.backup_path.mkdir(parents=True, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"scum_backup_{timestamp}"
            backup_file = self.backup_path / f"{backup_name}.zip"
            
            if progress_callback:
                progress_callback("Creating backup...", 10)
            
            # Create zip file
            shutil.make_archive(
                str(self.backup_path / backup_name),
                'zip',
                str(self.saves_dir)
            )
            
            if progress_callback:
                progress_callback("Backup completed!", 100)
            
            return str(backup_file)
            
        except Exception as e:
            if progress_callback:
                progress_callback(f"Backup failed: {str(e)}", 0)
            return None
    
    def list_backups(self) -> List[dict]:
        """List all available backups"""
        backups = []
        
        if not self.backup_path.exists():
            return backups
        
        for file in self.backup_path.glob("scum_backup_*.zip"):
            try:
                stats = file.stat()
                backups.append({
                    "name": file.name,
                    "path": str(file),
                    "size_mb": stats.st_size / (1024 ** 2),
                    "created": datetime.fromtimestamp(stats.st_mtime),
                })
            except Exception:
                pass
        
        return sorted(backups, key=lambda x: x["created"], reverse=True)
    
    def restore_backup(self, backup_path: str, progress_callback: Optional[Callable[[str, int], None]] = None) -> bool:
        """Restore a backup"""
        import zipfile
        
        backup_file = Path(backup_path)
        
        if not backup_file.exists():
            return False
        
        try:
            if progress_callback:
                progress_callback("Restoring backup...", 10)
            
            # Extract backup
            with zipfile.ZipFile(backup_file, 'r') as zip_ref:
                zip_ref.extractall(self.saves_dir)
            
            if progress_callback:
                progress_callback("Restore completed!", 100)
            
            return True
            
        except Exception as e:
            if progress_callback:
                progress_callback(f"Restore failed: {str(e)}", 0)
            return False
    
    def delete_backup(self, backup_path: str) -> bool:
        """Delete a backup file"""
        try:
            Path(backup_path).unlink()
            return True
        except Exception:
            return False
