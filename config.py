"""
Configuration settings for SCUM Dedicated Server Manager
"""
import os
import json
from pathlib import Path

# Application paths
APP_NAME = "SCUM Server Manager"
APP_VERSION = "1.0.0"

# Default paths
DEFAULT_STEAMCMD_PATH = Path(os.environ.get("PROGRAMFILES(X86)", "C:\\Program Files (x86)")) / "SteamCMD"
DEFAULT_SERVER_PATH = Path.home() / "SCUMServer"
CONFIG_FILE = Path.home() / ".scum_server_manager" / "config.json"

# Steam settings
STEAMCMD_URL = "https://steamcdn-a.akamaihd.net/client/installer/steamcmd.zip"
SCUM_SERVER_APP_ID = "3792580"  # SCUM Dedicated Server

# Server default settings
DEFAULT_SERVER_CONFIG = {
    "server_name": "SCUM Dedicated Server",
    "server_password": "",
    "admin_password": "changeme",
    "max_players": 64,
    "server_port": 7042,
    "query_port": 27015,
    "steam_port": 7043,
    "enable_vac": True,
    "enable_battleye": True,
}

# UI Theme colors
THEME = {
    "bg_dark": "#0f0f0f",
    "bg_medium": "#1a1a1a",
    "bg_light": "#252525",
    "accent_primary": "#00ff88",
    "accent_secondary": "#ff6b35",
    "accent_warning": "#ffb627",
    "accent_error": "#ff3366",
    "text_primary": "#ffffff",
    "text_secondary": "#888888",
    "text_muted": "#555555",
    "border_color": "#333333",
    "success": "#00ff88",
    "running": "#00ff88",
    "stopped": "#ff3366",
}


class AppConfig:
    """Application configuration manager"""
    
    def __init__(self):
        self.config_dir = CONFIG_FILE.parent
        self.config_file = CONFIG_FILE
        self.data = self._load_config()
    
    def _load_config(self) -> dict:
        """Load configuration from file"""
        if self.config_file.exists():
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        
        return self._get_default_config()
    
    def _get_default_config(self) -> dict:
        """Get default configuration"""
        return {
            "steamcmd_path": str(DEFAULT_STEAMCMD_PATH),
            "server_path": str(DEFAULT_SERVER_PATH),
            "auto_restart": False,
            "auto_update": False,
            "update_interval_hours": 24,
            "server_settings": DEFAULT_SERVER_CONFIG.copy(),
            "last_backup": None,
            "backup_path": str(Path.home() / "SCUMServerBackups"),
        }
    
    def save(self):
        """Save configuration to file"""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=4, ensure_ascii=False)
    
    def get(self, key: str, default=None):
        """Get configuration value"""
        return self.data.get(key, default)
    
    def set(self, key: str, value):
        """Set configuration value"""
        self.data[key] = value
        self.save()
    
    def get_server_setting(self, key: str, default=None):
        """Get server setting value"""
        return self.data.get("server_settings", {}).get(key, default)
    
    def set_server_setting(self, key: str, value):
        """Set server setting value"""
        if "server_settings" not in self.data:
            self.data["server_settings"] = {}
        self.data["server_settings"][key] = value
        self.save()
