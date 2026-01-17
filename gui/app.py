"""
Main Application Window for SCUM Server Manager
"""
import customtkinter as ctk
import threading
import time
from pathlib import Path

from config import THEME, AppConfig, APP_NAME, APP_VERSION
from steamcmd_manager import SteamCMDManager
from server_manager import ServerProcess, BackupManager
from gui.components import Sidebar
from gui.pages import (
    DashboardPage, InstallationPage, SettingsPage, 
    BackupPage, AboutPage, GameConfigPage, LogsPage, DiscordPage
)
from discord_bot import DiscordBot
from server_query import ServerQuery, ServerInfo


class SCUMServerManagerApp(ctk.CTk):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        
        # Configure window
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("1280x800")
        self.minsize(1024, 700)
        
        # Set appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        
        # Configure colors
        self.configure(fg_color=THEME["bg_dark"])
        
        # Load configuration
        self.config = AppConfig()
        
        # Initialize managers
        self._init_managers()
        
        # Create UI
        self._create_layout()
        self._create_sidebar()
        self._create_pages()
        
        # Scheduled restart tracking
        self._last_restart_time = None
        self._scheduled_restart_thread = None
        self._scheduled_restart_running = False
        self._countdown_notifications_sent = set()  # Track which countdown notifications were sent
        
        # Start update loop
        self._start_update_loop()
        
        # Start scheduled restart check
        self._start_scheduled_restart_loop()
        
        # Bind close event
        self.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _init_managers(self):
        """Initialize server managers"""
        steamcmd_path = self.config.get("steamcmd_path")
        server_path = self.config.get("server_path")
        backup_path = self.config.get("backup_path")
        
        # Create SteamCMD manager
        self.steamcmd_manager = SteamCMDManager(steamcmd_path, server_path)
        
        # Create server process manager
        self.server_process = ServerProcess(server_path, self.config)
        
        # Create backup manager
        self.backup_manager = BackupManager(server_path, backup_path)
        
        # Create Discord bot
        self.discord_bot = DiscordBot(self.config)
        self.discord_bot.start()
        
        # Create server query
        query_port = self.config.get_server_setting("query_port", 27015)
        self.server_query = ServerQuery("127.0.0.1", query_port)
        self.server_query.add_info_callback(self._on_server_info)
    
    def _create_layout(self):
        """Create main layout"""
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Main content area
        self.content_frame = ctk.CTkFrame(self, fg_color=THEME["bg_dark"])
        self.content_frame.grid(row=0, column=1, sticky="nsew")
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)
    
    def _create_sidebar(self):
        """Create navigation sidebar"""
        # Sidebar container
        sidebar_container = ctk.CTkFrame(self, fg_color=THEME["bg_medium"], corner_radius=0, width=220)
        sidebar_container.grid(row=0, column=0, sticky="nsew")
        sidebar_container.grid_propagate(False)
        
        # App logo/title
        logo_frame = ctk.CTkFrame(sidebar_container, fg_color="transparent")
        logo_frame.pack(fill="x", padx=15, pady=(25, 20))
        
        ctk.CTkLabel(
            logo_frame,
            text="⚔️",
            font=ctk.CTkFont(size=36)
        ).pack(side="left")
        
        title_frame = ctk.CTkFrame(logo_frame, fg_color="transparent")
        title_frame.pack(side="left", padx=10)
        
        ctk.CTkLabel(
            title_frame,
            text="SCUM",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color=THEME["accent_primary"]
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            title_frame,
            text="Server Manager",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_secondary"]
        ).pack(anchor="w")
        
        # Divider
        ctk.CTkFrame(sidebar_container, height=1, fg_color=THEME["border_color"]).pack(fill="x", padx=20, pady=10)
        
        # Navigation
        self.sidebar = Sidebar(sidebar_container)
        self.sidebar.pack(fill="both", expand=True, padx=5, pady=10)
        self.sidebar.set_page_callback(self._switch_page)
        
        self.sidebar.add_button("dashboard", "Dashboard", "📊")
        self.sidebar.add_button("installation", "Installation", "📦")
        self.sidebar.add_button("game_config", "Game Config", "🎮")
        self.sidebar.add_button("logs", "Logs & Feeds", "📋")
        self.sidebar.add_button("discord", "Discord Bot", "🤖")
        self.sidebar.add_button("settings", "Settings", "⚙️")
        self.sidebar.add_button("backup", "Backups", "💾")
        self.sidebar.add_button("about", "About", "ℹ️")
        
        # Server status at bottom
        status_frame = ctk.CTkFrame(sidebar_container, fg_color=THEME["bg_light"], corner_radius=10)
        status_frame.pack(fill="x", padx=15, pady=(10, 20))
        
        self.sidebar_status_dot = ctk.CTkLabel(
            status_frame,
            text="●",
            font=ctk.CTkFont(size=12),
            text_color=THEME["stopped"]
        )
        self.sidebar_status_dot.pack(side="left", padx=(15, 5), pady=12)
        
        self.sidebar_status_text = ctk.CTkLabel(
            status_frame,
            text="Server Offline",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_secondary"]
        )
        self.sidebar_status_text.pack(side="left", padx=(0, 15), pady=12)
        
        # Add status callback
        self.server_process.add_status_callback(self._update_sidebar_status)
        self.server_process.add_status_callback(self._send_discord_status)
    
    def _create_pages(self):
        """Create all pages"""
        self.pages = {}
        
        # Dashboard
        self.pages["dashboard"] = DashboardPage(self.content_frame, self.config)
        self.pages["dashboard"].set_managers(self.server_process, self.steamcmd_manager)
        
        # Installation
        self.pages["installation"] = InstallationPage(self.content_frame, self.config)
        self.pages["installation"].set_steamcmd_manager(self.steamcmd_manager)
        
        # Game Configuration
        self.pages["game_config"] = GameConfigPage(self.content_frame, self.config)
        
        # Logs & Feeds
        self.pages["logs"] = LogsPage(self.content_frame, self.config)
        self.pages["logs"].set_server_process(self.server_process)
        self.pages["logs"].set_discord_bot(self.discord_bot)
        
        # Discord Integration
        self.pages["discord"] = DiscordPage(self.content_frame, self.config)
        self.pages["discord"].set_discord_bot(self.discord_bot)
        self.pages["discord"].set_server_process(self.server_process)
        
        # Settings
        self.pages["settings"] = SettingsPage(self.content_frame, self.config)
        
        # Backup
        self.pages["backup"] = BackupPage(self.content_frame, self.config)
        self.pages["backup"].set_backup_manager(self.backup_manager)
        
        # About
        self.pages["about"] = AboutPage(self.content_frame)
        
        # Place all pages
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")
        
        # Show dashboard by default
        self._switch_page("dashboard")
    
    def _switch_page(self, page_id: str):
        """Switch to a page"""
        if hasattr(self, 'pages') and page_id in self.pages:
            self.pages[page_id].tkraise()
    
    def _update_sidebar_status(self, status: str, data: dict):
        """Update sidebar status indicator"""
        if status == "running":
            self.sidebar_status_dot.configure(text_color=THEME["running"])
            self.sidebar_status_text.configure(text="Server Online")
        elif status == "stopped":
            self.sidebar_status_dot.configure(text_color=THEME["stopped"])
            self.sidebar_status_text.configure(text="Server Offline")
        elif status == "error":
            self.sidebar_status_dot.configure(text_color=THEME["accent_warning"])
            self.sidebar_status_text.configure(text="Server Error")
    
    def _send_discord_status(self, status: str, data: dict):
        """Send server status to Discord"""
        if not self.discord_bot:
            return
        
        try:
            if status == "running":
                uptime = data.get("uptime", "")
                details = f"PID: {data.get('pid', 'N/A')}"
                self.discord_bot.send_server_status("🟢 ONLINE", details)
                # Start server query
                self.server_query.start_auto_refresh(15)
                # Initialize scheduled restart timer
                if self._last_restart_time is None:
                    import time
                    self._last_restart_time = time.time()
                    self._countdown_notifications_sent.clear()  # Reset notifications
                    self._update_next_restart_time()
            elif status == "stopped":
                exit_code = data.get("exit_code", "")
                details = f"Exit code: {exit_code}" if exit_code else None
                self.discord_bot.send_server_status("🔴 OFFLINE", details)
                # Stop server query and reset player count
                # Reset scheduled restart timer
                self._last_restart_time = None
                self._update_next_restart_time()
                self.server_query.stop_auto_refresh()
                self._update_player_count(0, 64)
            elif status == "error":
                message = data.get("message", "Unknown error")
                self.discord_bot.send_server_status("⚠️ ERROR", message)
        except Exception:
            pass  # Silently fail
    
    def _on_server_info(self, info: ServerInfo):
        """Handle server info updates from query"""
        self.after(0, lambda: self._update_player_count(info.players, info.max_players))
    
    def _update_player_count(self, current: int, max_players: int):
        """Update player count on all pages"""
        # Update Dashboard
        if "dashboard" in self.pages:
            self.pages["dashboard"].update_player_count(current, max_players)
        
        # Update Discord page
        if "discord" in self.pages:
            self.pages["discord"].update_player_count(current, max_players)
    
    def _start_update_loop(self):
        """Start the stats update loop"""
        self._update_running = True
        
        def update_loop():
            while self._update_running:
                try:
                    # Always get stats, even if server is not running (will show 0)
                    stats = self.server_process.get_system_stats()
                    self.after(0, lambda s=stats: self._update_stats(s))
                    time.sleep(2)
                except Exception as e:
                    # Log error for debugging
                    import traceback
                    print(f"Update loop error: {e}")
                    traceback.print_exc()
                    time.sleep(2)
        
        self._update_thread = threading.Thread(target=update_loop, daemon=True)
        self._update_thread.start()
    
    def _update_stats(self, stats: dict):
        """Update stats on UI"""
        if "dashboard" in self.pages:
            self.pages["dashboard"].update_stats(stats)
            # Also update uptime
            if self.server_process.is_running:
                uptime = self.server_process.uptime
                self.pages["dashboard"].update_uptime(uptime or "")
            else:
                self.pages["dashboard"].update_uptime("")
    
    def _start_scheduled_restart_loop(self):
        """Start scheduled restart check loop"""
        self._scheduled_restart_running = True
        
        def restart_loop():
            while self._scheduled_restart_running:
                try:
                    enabled = self.config.get("scheduled_restart_enabled", False)
                    interval_hours = self.config.get("restart_interval_hours", 6)
                    
                    if enabled and self.server_process.is_running:
                        now = time.time()
                        
                        # Initialize last restart time if not set
                        if self._last_restart_time is None:
                            self._last_restart_time = now
                            self._countdown_notifications_sent.clear()  # Reset notifications
                            self.after(0, lambda: self._update_next_restart_time())
                        
                        # Calculate time until restart
                        elapsed_hours = (now - self._last_restart_time) / 3600
                        remaining_hours = interval_hours - elapsed_hours
                        remaining_minutes = int(remaining_hours * 60)
                        
                        # Send countdown notifications
                        if remaining_minutes > 0 and remaining_minutes <= 60:
                            # Send notifications at 5, 1 minutes before restart
                            for notify_min in [5, 1]:
                                if remaining_minutes <= notify_min and notify_min not in self._countdown_notifications_sent:
                                    self._countdown_notifications_sent.add(notify_min)
                                    self.after(0, lambda m=notify_min: self._send_restart_countdown(m))
                        
                        # Check if interval has passed
                        if elapsed_hours >= interval_hours:
                            # Clear countdown notifications for next cycle
                            self._countdown_notifications_sent.clear()
                            # Restart server
                            self.after(0, lambda: self._perform_scheduled_restart())
                            self._last_restart_time = now
                    
                    # Update next restart time display
                    self.after(0, lambda: self._update_next_restart_time())
                    
                    time.sleep(60)  # Check every minute
                except Exception as e:
                    import traceback
                    print(f"Scheduled restart loop error: {e}")
                    traceback.print_exc()
                    time.sleep(60)
        
        self._scheduled_restart_thread = threading.Thread(target=restart_loop, daemon=True)
        self._scheduled_restart_thread.start()
    
    def _send_restart_countdown(self, minutes: int):
        """Send Discord notification for restart countdown"""
        if self.discord_bot:
            try:
                self.discord_bot.send_scheduled_restart(countdown_minutes=minutes)
            except Exception:
                pass
    
    def _perform_scheduled_restart(self):
        """Perform scheduled server restart"""
        if self.server_process.is_running:
            # Send Discord notification
            if self.discord_bot:
                try:
                    self.discord_bot.send_scheduled_restart(restarting=True)
                except Exception:
                    pass
            
            # Update last restart time before restarting
            import time
            self._last_restart_time = time.time()
            self.server_process.restart()
            if "settings" in self.pages:
                self.pages["settings"].next_restart_label.configure(
                    text="Server restarting...",
                    text_color=THEME["accent_warning"]
                )
    
    def _update_next_restart_time(self):
        """Update next restart time display in Settings page"""
        if "settings" in self.pages:
            enabled = self.config.get("scheduled_restart_enabled", False)
            interval_hours = self.config.get("restart_interval_hours", 6)
            
            if enabled and self.server_process.is_running and self._last_restart_time:
                from datetime import datetime, timedelta
                next_restart = datetime.fromtimestamp(self._last_restart_time) + timedelta(hours=interval_hours)
                next_restart_str = next_restart.strftime("%Y-%m-%d %H:%M:%S")
                self.pages["settings"].next_restart_label.configure(
                    text=f"Next restart: {next_restart_str}",
                    text_color=THEME["accent_primary"]
                )
            elif enabled and not self.server_process.is_running:
                self.pages["settings"].next_restart_label.configure(
                    text="Next restart: Waiting for server to start",
                    text_color=THEME["text_muted"]
                )
            else:
                self.pages["settings"].next_restart_label.configure(
                    text="Next restart: Not scheduled",
                    text_color=THEME["text_muted"]
                )
    
    def _on_close(self):
        """Handle window close"""
        self._update_running = False
        self._scheduled_restart_running = False
        
        # Stop Discord bot
        if self.discord_bot:
            self.discord_bot.stop()
        
        # Stop server query
        if self.server_query:
            self.server_query.stop_auto_refresh()
        
        if self.server_process.is_running:
            from tkinter import messagebox
            if messagebox.askyesno("Confirm Exit", "Server is still running. Do you want to stop it and exit?"):
                self.server_process.stop()
                self.destroy()
        else:
            self.destroy()


def run_app():
    """Run the application"""
    app = SCUMServerManagerApp()
    app.mainloop()
