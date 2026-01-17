"""
Discord Bot Integration for SCUM Server Manager
Sends server notifications to Discord channels
"""
import threading
import queue
import time
import json
from datetime import datetime
from typing import Optional, Dict, Callable
import requests

from config import AppConfig


class DiscordWebhook:
    """Simple Discord webhook sender"""
    
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
    
    def send(self, content: str = None, embed: dict = None) -> bool:
        """Send message to webhook"""
        if not self.webhook_url:
            return False
        
        try:
            payload = {}
            if content:
                payload["content"] = content
            if embed:
                payload["embeds"] = [embed]
            
            response = requests.post(
                self.webhook_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            return response.status_code in [200, 204]
        except Exception as e:
            print(f"Discord webhook error: {e}")
            return False


class DiscordBot:
    """
    Discord Bot for SCUM Server notifications
    Uses webhooks for simplicity (no bot token needed for basic notifications)
    """
    
    EMBED_COLORS = {
        "kill": 0xFF3366,      # Red
        "chat": 0x00FF88,      # Green
        "admin": 0xFFB627,     # Yellow/Orange
        "gameplay": 0xFF6B35,  # Orange
        "server": 0x5865F2,    # Discord Blue
        "status": 0x00FF88,    # Green
        "error": 0xFF3366,     # Red
    }
    
    FEED_ICONS = {
        "kill": "💀",
        "chat": "💬",
        "admin": "🛡️",
        "gameplay": "🎮",
        "server": "🖥️",
        "status": "📊",
    }
    
    def __init__(self, config: AppConfig):
        self.config = config
        self._running = False
        self._message_queue = queue.Queue()
        self._worker_thread: Optional[threading.Thread] = None
        self._webhooks: Dict[str, DiscordWebhook] = {}
        self._status_callbacks = []
        
        # Load settings
        self._load_settings()
    
    def _load_settings(self):
        """Load Discord settings from config"""
        self.settings = self.config.get("discord_settings", self._get_default_settings())
        
        # Create webhook instances
        self._webhooks = {}
        for feed_type in ["kill", "chat", "admin", "gameplay", "server"]:
            webhook_url = self.settings.get(f"{feed_type}_webhook", "")
            if webhook_url:
                self._webhooks[feed_type] = DiscordWebhook(webhook_url)
    
    def _get_default_settings(self) -> dict:
        """Get default Discord settings"""
        return {
            "enabled": False,
            "bot_token": "",
            "server_name": "SCUM Server",
            
            # Webhook URLs for each feed
            "kill_webhook": "",
            "chat_webhook": "",
            "admin_webhook": "",
            "gameplay_webhook": "",
            "server_webhook": "",
            
            # Enable/disable each feed
            "kill_enabled": True,
            "chat_enabled": True,
            "admin_enabled": True,
            "gameplay_enabled": True,
            "server_enabled": True,
            
            # Message format options
            "use_embeds": True,
            "include_timestamp": True,
            "mention_role_id": "",
            
            # Rate limiting
            "rate_limit_seconds": 1,
        }
    
    def save_settings(self, settings: dict):
        """Save Discord settings"""
        self.settings = settings
        self.config.set("discord_settings", settings)
        self._load_settings()
    
    def add_status_callback(self, callback: Callable[[str, str], None]):
        """Add callback for status updates (status, message)"""
        self._status_callbacks.append(callback)
    
    def _notify_status(self, status: str, message: str):
        """Notify status callbacks"""
        for callback in self._status_callbacks:
            try:
                callback(status, message)
            except Exception:
                pass
    
    def start(self):
        """Start the Discord bot worker"""
        if self._running:
            return
        
        if not self.settings.get("enabled", False):
            self._notify_status("disabled", "Discord notifications disabled")
            return
        
        self._running = True
        self._worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self._worker_thread.start()
        self._notify_status("running", "Discord bot started")
    
    def stop(self):
        """Stop the Discord bot worker"""
        self._running = False
        if self._worker_thread:
            self._worker_thread.join(timeout=5)
        self._notify_status("stopped", "Discord bot stopped")
    
    def _worker_loop(self):
        """Worker thread for processing messages"""
        rate_limit = self.settings.get("rate_limit_seconds", 1)
        
        while self._running:
            try:
                # Get message from queue with timeout
                try:
                    message = self._message_queue.get(timeout=1)
                except queue.Empty:
                    continue
                
                # Process message
                self._send_message(message)
                
                # Rate limiting
                time.sleep(rate_limit)
                
            except Exception as e:
                self._notify_status("error", f"Worker error: {e}")
    
    def _send_message(self, message: dict):
        """Send a message to Discord"""
        feed_type = message.get("type", "server")
        
        # Check if feed is enabled
        if not self.settings.get(f"{feed_type}_enabled", True):
            return
        
        # Get webhook
        webhook = self._webhooks.get(feed_type)
        if not webhook:
            # Try server webhook as fallback
            webhook = self._webhooks.get("server")
        
        if not webhook:
            return
        
        # Build message
        if self.settings.get("use_embeds", True):
            embed = self._build_embed(message)
            success = webhook.send(embed=embed)
        else:
            content = self._build_text(message)
            success = webhook.send(content=content)
        
        if not success:
            self._notify_status("error", f"Failed to send {feed_type} message")
    
    def _build_embed(self, message: dict) -> dict:
        """Build Discord embed"""
        feed_type = message.get("type", "server")
        
        # Use custom color if provided, otherwise use default for feed type
        embed_color = message.get("color", self.EMBED_COLORS.get(feed_type, 0x5865F2))
        
        embed = {
            "title": f"{self.FEED_ICONS.get(feed_type, '📢')} {message.get('title', feed_type.title())}",
            "description": message.get("content", ""),
            "color": embed_color,
            "footer": {
                "text": self.settings.get("server_name", "SCUM Server")
            }
        }
        
        if self.settings.get("include_timestamp", True):
            embed["timestamp"] = datetime.utcnow().isoformat()
        
        # Add fields if present
        if "fields" in message:
            embed["fields"] = message["fields"]
        
        # Add player info
        if "player" in message:
            embed["author"] = {
                "name": message["player"]
            }
        
        return embed
    
    def _build_text(self, message: dict) -> str:
        """Build plain text message"""
        feed_type = message.get("type", "server")
        icon = self.FEED_ICONS.get(feed_type, "📢")
        
        text = f"{icon} **{message.get('title', feed_type.title())}**\n"
        text += message.get("content", "")
        
        if "player" in message:
            text = f"[{message['player']}] {text}"
        
        return text
    
    # === Public methods for sending notifications ===
    
    def send_kill(self, killer: str, victim: str, weapon: str = None):
        """Send kill notification"""
        content = f"**{killer}** killed **{victim}**"
        if weapon:
            content += f" with {weapon}"
        
        self._message_queue.put({
            "type": "kill",
            "title": "Kill Feed",
            "content": content,
            "fields": [
                {"name": "Killer", "value": killer, "inline": True},
                {"name": "Victim", "value": victim, "inline": True},
            ]
        })
    
    def send_chat(self, player: str, message: str, channel: str = "Global"):
        """Send chat message notification"""
        self._message_queue.put({
            "type": "chat",
            "title": f"{channel} Chat",
            "content": message,
            "player": player,
        })
    
    def send_admin(self, action: str, details: str = None):
        """Send admin action notification"""
        content = action
        if details:
            content += f"\n{details}"
        
        self._message_queue.put({
            "type": "admin",
            "title": "Admin Action",
            "content": content,
        })
    
    def send_gameplay(self, event: str, details: str = None, player: str = None):
        """Send gameplay event notification"""
        content = event
        if details:
            content += f"\n{details}"
        
        msg = {
            "type": "gameplay",
            "title": "Gameplay Event",
            "content": content,
        }
        if player:
            msg["player"] = player
        
        self._message_queue.put(msg)
    
    def send_server_status(self, status: str, details: str = None):
        """Send server status notification"""
        content = f"Server is now **{status}**"
        if details:
            content += f"\n{details}"
        
        self._message_queue.put({
            "type": "server",
            "title": "Server Status",
            "content": content,
        })
    
    def send_scheduled_restart(self, countdown_minutes: int = None, restarting: bool = False):
        """Send scheduled restart notification"""
        if restarting:
            content = "🔄 **Server Auto Restart**\nServer is restarting now..."
            color = 0xFFAA00  # Orange
        elif countdown_minutes:
            if countdown_minutes >= 60:
                hours = countdown_minutes // 60
                mins = countdown_minutes % 60
                time_str = f"{hours}h {mins}m" if mins > 0 else f"{hours}h"
            else:
                time_str = f"{countdown_minutes}m"
            content = f"⏰ **Server Auto Restart**\nServer will restart in **{time_str}**"
            color = 0xFFD700  # Gold
        else:
            content = "⏰ **Server Auto Restart**\nServer restart scheduled"
            color = 0xFFD700
        
        self._message_queue.put({
            "type": "server",
            "title": "Server Auto Restart",
            "content": content,
            "color": color,
        })
    
    def send_player_join(self, player: str):
        """Send player join notification"""
        self._message_queue.put({
            "type": "gameplay",
            "title": "Player Connected",
            "content": f"**{player}** joined the server",
            "player": player,
        })
    
    def send_player_leave(self, player: str):
        """Send player leave notification"""
        self._message_queue.put({
            "type": "gameplay",
            "title": "Player Disconnected",
            "content": f"**{player}** left the server",
            "player": player,
        })
    
    def test_webhook(self, webhook_url: str, feed_type: str = "server") -> bool:
        """Test a webhook URL"""
        webhook = DiscordWebhook(webhook_url)
        embed = {
            "title": f"{self.FEED_ICONS.get(feed_type, '📢')} Test Message",
            "description": "This is a test message from SCUM Server Manager",
            "color": self.EMBED_COLORS.get(feed_type, 0x5865F2),
            "footer": {"text": "If you see this, the webhook is working!"},
            "timestamp": datetime.utcnow().isoformat()
        }
        return webhook.send(embed=embed)
