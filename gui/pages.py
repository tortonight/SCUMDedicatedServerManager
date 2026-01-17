"""
GUI Pages for SCUM Server Manager
"""
import customtkinter as ctk
import threading
from pathlib import Path
from typing import Optional
from tkinter import filedialog, messagebox

from config import THEME, AppConfig
from gui.components import (
    GlowButton, OutlineButton, StatusCard, ConsoleOutput,
    ProgressCard, SettingEntry, SettingSwitch, SectionHeader
)
from gui.game_config_page import SliderSetting

# Re-export GameConfigPage
from gui.game_config_page import GameConfigPage

# Re-export LogsPage
from gui.logs_page import LogsPage

# Re-export DiscordPage
from gui.discord_page import DiscordPage


class DashboardPage(ctk.CTkFrame):
    """Main dashboard page"""
    
    def __init__(self, master, app_config: AppConfig, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.config = app_config
        self.server_process = None
        self.steamcmd_manager = None
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        self._create_header()
        self._create_status_cards()
        self._create_console()
        self._create_controls()
    
    def _create_header(self):
        """Create page header"""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=30, pady=(30, 20))
        
        # Title
        title = ctk.CTkLabel(
            header,
            text="⚔️  SCUM SERVER DASHBOARD",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=THEME["text_primary"]
        )
        title.pack(side="left")
        
        # Server status indicator
        self.status_frame = ctk.CTkFrame(
            header,
            fg_color=THEME["bg_medium"],
            corner_radius=20
        )
        self.status_frame.pack(side="right", padx=10)
        
        self.status_dot = ctk.CTkLabel(
            self.status_frame,
            text="●",
            font=ctk.CTkFont(size=16),
            text_color=THEME["stopped"]
        )
        self.status_dot.pack(side="left", padx=(15, 5), pady=8)
        
        self.status_text = ctk.CTkLabel(
            self.status_frame,
            text="STOPPED",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=THEME["text_secondary"]
        )
        self.status_text.pack(side="left", padx=(0, 15), pady=8)
    
    def _create_status_cards(self):
        """Create status cards row"""
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.grid(row=1, column=0, sticky="ew", padx=30, pady=10)
        cards_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="card")
        
        # Server uptime
        self.uptime_card = StatusCard(
            cards_frame,
            title="Uptime",
            value="--:--:--",
            icon="⏱️"
        )
        self.uptime_card.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # Players Online - Enhanced
        self.players_card = StatusCard(
            cards_frame,
            title="Players Online",
            value="0/64",
            icon="👥"
        )
        self.players_card.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        
        # CPU usage
        self.cpu_card = StatusCard(
            cards_frame,
            title="CPU Usage",
            value="0%",
            icon="💻"
        )
        self.cpu_card.grid(row=0, column=2, sticky="nsew", padx=5, pady=5)
        
        # Memory usage
        self.memory_card = StatusCard(
            cards_frame,
            title="Memory",
            value="0 MB",
            icon="📊"
        )
        self.memory_card.grid(row=0, column=3, sticky="nsew", padx=5, pady=5)
        
        # Store current player count
        self._player_count = 0
        self._max_players = 64
    
    def _create_console(self):
        """Create console output area"""
        console_frame = ctk.CTkFrame(self, fg_color="transparent")
        console_frame.grid(row=2, column=0, sticky="nsew", padx=30, pady=10)
        console_frame.grid_columnconfigure(0, weight=1)
        console_frame.grid_rowconfigure(1, weight=1)
        
        # Console header
        console_header = ctk.CTkFrame(console_frame, fg_color="transparent")
        console_header.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        ctk.CTkLabel(
            console_header,
            text="📜 Server Console",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=THEME["text_primary"]
        ).pack(side="left")
        
        OutlineButton(
            console_header,
            text="Clear",
            command=self._clear_console,
            width=80,
            height=32,
            color="secondary"
        ).pack(side="right")
        
        # Console output
        self.console = ConsoleOutput(console_frame, height=250)
        self.console.grid(row=1, column=0, sticky="nsew")
        
        # Welcome message
        self.console.append("Welcome to SCUM Dedicated Server Manager v1.0.0")
        self.console.append("Ready to manage your server!")
    
    def _create_controls(self):
        """Create control buttons"""
        controls_frame = ctk.CTkFrame(self, fg_color="transparent")
        controls_frame.grid(row=3, column=0, sticky="ew", padx=30, pady=(10, 30))
        
        # Control buttons
        buttons_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        buttons_frame.pack(fill="x")
        
        self.start_btn = GlowButton(
            buttons_frame,
            text="▶  Start Server",
            command=self._start_server,
            color="primary",
            width=160,
            height=45
        )
        self.start_btn.pack(side="left", padx=5)
        
        self.stop_btn = GlowButton(
            buttons_frame,
            text="⏹  Stop Server",
            command=self._stop_server,
            color="error",
            width=160,
            height=45
        )
        self.stop_btn.pack(side="left", padx=5)
        
        self.restart_btn = OutlineButton(
            buttons_frame,
            text="🔄  Restart",
            command=self._restart_server,
            color="warning",
            width=140,
            height=45
        )
        self.restart_btn.pack(side="left", padx=5)
        
        # Quick actions
        OutlineButton(
            buttons_frame,
            text="📁  Open Folder",
            command=self._open_server_folder,
            color="secondary",
            width=140,
            height=45
        ).pack(side="right", padx=5)
    
    def set_managers(self, server_process, steamcmd_manager):
        """Set server and steamcmd managers"""
        self.server_process = server_process
        self.steamcmd_manager = steamcmd_manager
        
        if self.server_process:
            self.server_process.add_status_callback(self._on_status_change)
            self.server_process.add_output_callback(self._on_output)
    
    def _on_status_change(self, status: str, data: dict):
        """Handle server status changes"""
        if status == "running":
            self.status_dot.configure(text_color=THEME["running"])
            self.status_text.configure(text="RUNNING")
            # Update uptime if provided
            if data.get("uptime"):
                self.uptime_card.set_value(data["uptime"])
        elif status == "stopped":
            self.status_dot.configure(text_color=THEME["stopped"])
            self.status_text.configure(text="STOPPED")
            self.uptime_card.set_value("--:--:--")
        elif status == "error":
            self.status_dot.configure(text_color=THEME["accent_warning"])
            self.status_text.configure(text="ERROR")
    
    def _on_output(self, text: str):
        """Handle server output"""
        self.console.append(text)
    
    def _start_server(self):
        """Start the server"""
        if self.server_process:
            if not self.steamcmd_manager.is_server_installed():
                self.console.append("[Manager] Server is not installed! Go to Installation tab first.")
                return
            self.server_process.start()
    
    def _stop_server(self):
        """Stop the server"""
        if self.server_process:
            self.server_process.stop()
    
    def _restart_server(self):
        """Restart the server"""
        if self.server_process:
            self.server_process.restart()
    
    def _clear_console(self):
        """Clear the console"""
        self.console.clear()
    
    def _open_server_folder(self):
        """Open server folder in explorer"""
        import os
        server_path = Path(self.config.get("server_path"))
        if server_path.exists():
            os.startfile(str(server_path))
        else:
            messagebox.showwarning("Warning", "Server folder does not exist!")
    
    def update_stats(self, stats: dict):
        """Update statistics cards"""
        self.cpu_card.set_value(f"{stats.get('server_cpu', 0):.1f}%")
        self.memory_card.set_value(f"{stats.get('server_memory_mb', 0):.0f} MB")
    
    def update_uptime(self, uptime: str):
        """Update uptime display"""
        if uptime:
            self.uptime_card.set_value(uptime)
        else:
            self.uptime_card.set_value("--:--:--")
    
    def update_player_count(self, current: int, max_players: int):
        """Update player count display with emoji indicator"""
        self._player_count = current
        self._max_players = max_players
        
        # Determine status emoji based on population
        if current == 0:
            emoji = "😴"  # Empty
            color = THEME["text_muted"]
        elif current < max_players * 0.25:
            emoji = "🟢"  # Low
            color = THEME["accent_primary"]
        elif current < max_players * 0.5:
            emoji = "🟡"  # Medium-Low
            color = THEME["accent_primary"]
        elif current < max_players * 0.75:
            emoji = "🟠"  # Medium-High
            color = THEME["accent_warning"]
        elif current < max_players:
            emoji = "🔴"  # High
            color = THEME["accent_secondary"]
        else:
            emoji = "🔥"  # Full
            color = THEME["accent_error"]
        
        # Update card
        self.players_card.set_value(f"{emoji} {current}/{max_players}", color)
        self.players_card.set_icon_color(color)


class InstallationPage(ctk.CTkFrame):
    """Server installation and update page"""
    
    def __init__(self, master, app_config: AppConfig, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.config = app_config
        self.steamcmd_manager = None
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self._create_header()
        self._create_scrollable_content()
    
    def _create_header(self):
        """Create page header"""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=30, pady=(30, 10))
        
        ctk.CTkLabel(
            header,
            text="📦  Installation & Updates",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=THEME["text_primary"]
        ).pack(side="left")
    
    def _create_scrollable_content(self):
        """Create scrollable content area"""
        # Scrollable frame for all content
        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_fg_color=THEME["bg_medium"],
            scrollbar_button_color=THEME["border_color"],
            scrollbar_button_hover_color=THEME["accent_primary"]
        )
        self.scroll_frame.grid(row=1, column=0, sticky="nsew", padx=30, pady=10)
        self.scroll_frame.grid_columnconfigure(0, weight=1)
        
        self._create_path_settings()
        self._create_install_section()
        self._create_progress_section()
    
    def _create_path_settings(self):
        """Create path settings section"""
        section = ctk.CTkFrame(self.scroll_frame, fg_color=THEME["bg_medium"], corner_radius=12)
        section.pack(fill="x", pady=5)
        section.grid_columnconfigure(1, weight=1)
        
        SectionHeader(section, "📁 Paths").grid(row=0, column=0, columnspan=3, sticky="ew", padx=20, pady=(15, 15))
        
        # SteamCMD path
        ctk.CTkLabel(
            section,
            text="SteamCMD Path:",
            font=ctk.CTkFont(size=13),
            text_color=THEME["text_secondary"]
        ).grid(row=1, column=0, sticky="w", padx=20, pady=5)
        
        self.steamcmd_entry = ctk.CTkEntry(
            section,
            height=36,
            fg_color=THEME["bg_dark"],
            border_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=13)
        )
        self.steamcmd_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=5)
        self.steamcmd_entry.insert(0, self.config.get("steamcmd_path", ""))
        
        OutlineButton(
            section,
            text="Browse",
            command=lambda: self._browse_path(self.steamcmd_entry, "steamcmd_path"),
            width=80,
            height=36
        ).grid(row=1, column=2, padx=(0, 20), pady=5)
        
        # Server path
        ctk.CTkLabel(
            section,
            text="Server Path:",
            font=ctk.CTkFont(size=13),
            text_color=THEME["text_secondary"]
        ).grid(row=2, column=0, sticky="w", padx=20, pady=5)
        
        self.server_entry = ctk.CTkEntry(
            section,
            height=36,
            fg_color=THEME["bg_dark"],
            border_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=13)
        )
        self.server_entry.grid(row=2, column=1, sticky="ew", padx=10, pady=5)
        self.server_entry.insert(0, self.config.get("server_path", ""))
        
        OutlineButton(
            section,
            text="Browse",
            command=lambda: self._browse_path(self.server_entry, "server_path"),
            width=80,
            height=36
        ).grid(row=2, column=2, padx=(0, 20), pady=(5, 20))
    
    def _create_install_section(self):
        """Create installation buttons section"""
        section = ctk.CTkFrame(self.scroll_frame, fg_color=THEME["bg_medium"], corner_radius=12)
        section.pack(fill="x", pady=5)
        
        SectionHeader(section, "🔧 Actions").pack(fill="x", padx=20, pady=(15, 10))
        
        buttons_frame = ctk.CTkFrame(section, fg_color="transparent")
        buttons_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        # Status labels
        self.steamcmd_status = ctk.CTkLabel(
            buttons_frame,
            text="SteamCMD: Not Checked",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_secondary"]
        )
        self.steamcmd_status.pack(anchor="w", pady=5)
        
        self.server_status = ctk.CTkLabel(
            buttons_frame,
            text="Server: Not Checked",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_secondary"]
        )
        self.server_status.pack(anchor="w", pady=(0, 15))
        
        # Buttons
        btn_row = ctk.CTkFrame(buttons_frame, fg_color="transparent")
        btn_row.pack(fill="x")
        
        GlowButton(
            btn_row,
            text="Install SteamCMD",
            command=self._install_steamcmd,
            color="primary",
            width=160
        ).pack(side="left", padx=5)
        
        GlowButton(
            btn_row,
            text="Install Server",
            command=self._install_server,
            color="primary",
            width=160
        ).pack(side="left", padx=5)
        
        OutlineButton(
            btn_row,
            text="Update Server",
            command=self._update_server,
            color="warning",
            width=140
        ).pack(side="left", padx=5)
        
        OutlineButton(
            btn_row,
            text="Verify Files",
            command=self._verify_server,
            color="secondary",
            width=140
        ).pack(side="left", padx=5)
    
    def _create_progress_section(self):
        """Create progress section"""
        section = ctk.CTkFrame(self.scroll_frame, fg_color=THEME["bg_medium"], corner_radius=12)
        section.pack(fill="x", pady=5)
        section.grid_columnconfigure(0, weight=1)
        
        SectionHeader(section, "📊 Progress").pack(fill="x", padx=20, pady=(15, 10))
        
        self.progress_card = ProgressCard(section, title="")
        self.progress_card.pack(fill="x", padx=20, pady=(0, 10))
        
        # Output console with more height
        self.output_console = ConsoleOutput(section, height=200)
        self.output_console.pack(fill="x", padx=20, pady=(0, 20))
    
    def set_steamcmd_manager(self, manager):
        """Set SteamCMD manager"""
        self.steamcmd_manager = manager
        self._check_installation_status()
    
    def _check_installation_status(self):
        """Check and update installation status"""
        if self.steamcmd_manager:
            if self.steamcmd_manager.is_steamcmd_installed():
                self.steamcmd_status.configure(
                    text="SteamCMD: ✅ Installed",
                    text_color=THEME["success"]
                )
            else:
                self.steamcmd_status.configure(
                    text="SteamCMD: ❌ Not Installed",
                    text_color=THEME["accent_error"]
                )
            
            if self.steamcmd_manager.is_server_installed():
                self.server_status.configure(
                    text="Server: ✅ Installed",
                    text_color=THEME["success"]
                )
            else:
                self.server_status.configure(
                    text="Server: ❌ Not Installed",
                    text_color=THEME["accent_error"]
                )
    
    def _browse_path(self, entry, config_key):
        """Browse for directory"""
        path = filedialog.askdirectory()
        if path:
            entry.delete(0, "end")
            entry.insert(0, path)
            self.config.set(config_key, path)
            
            # Update steamcmd manager paths
            if self.steamcmd_manager:
                self.steamcmd_manager.steamcmd_path = Path(self.config.get("steamcmd_path"))
                self.steamcmd_manager.server_path = Path(self.config.get("server_path"))
                self.steamcmd_manager.steamcmd_exe = self.steamcmd_manager.steamcmd_path / "steamcmd.exe"
                self._check_installation_status()
    
    def _progress_callback(self, status: str, percent: int):
        """Handle progress updates - show status in console"""
        self.progress_card.update_progress(status, percent)
        # Show status in console
        if status and not status.startswith("["):  # Avoid duplicate timestamps
            self.after(0, lambda s=status, p=percent: self.output_console.append(f"{s} ({p}%)"))
    
    def _output_callback(self, text: str):
        """Handle output"""
        self.output_console.append(text)
    
    def _install_steamcmd(self):
        """Install SteamCMD"""
        if self.steamcmd_manager:
            # Update paths from entry fields first
            steamcmd_path = self.steamcmd_entry.get().strip()
            server_path = self.server_entry.get().strip()
            
            if not steamcmd_path:
                self.output_console.append("Error: Please set SteamCMD path first!")
                return
            
            self.config.set("steamcmd_path", steamcmd_path)
            self.config.set("server_path", server_path)
            self.steamcmd_manager.steamcmd_path = Path(steamcmd_path)
            self.steamcmd_manager.server_path = Path(server_path)
            self.steamcmd_manager.steamcmd_exe = self.steamcmd_manager.steamcmd_path / "steamcmd.exe"
            
            self.output_console.clear()
            self.progress_card.reset()
            self.output_console.append(f"Installing SteamCMD to: {steamcmd_path}")
            
            def task():
                success = self.steamcmd_manager.download_steamcmd(self._progress_callback)
                self.after(0, self._check_installation_status)
                if success:
                    self.after(0, lambda: self.output_console.append("✅ SteamCMD installed successfully!"))
                else:
                    self.after(0, lambda: self.output_console.append("❌ SteamCMD installation failed!"))
            
            threading.Thread(target=task, daemon=True).start()
    
    def _install_server(self):
        """Install SCUM server"""
        if self.steamcmd_manager:
            # Update paths from entry fields first
            steamcmd_path = self.steamcmd_entry.get().strip()
            server_path = self.server_entry.get().strip()
            
            if not steamcmd_path or not server_path:
                self.output_console.append("Error: Please set both SteamCMD and Server paths first!")
                return
            
            self.config.set("steamcmd_path", steamcmd_path)
            self.config.set("server_path", server_path)
            self.steamcmd_manager.steamcmd_path = Path(steamcmd_path)
            self.steamcmd_manager.server_path = Path(server_path)
            self.steamcmd_manager.steamcmd_exe = self.steamcmd_manager.steamcmd_path / "steamcmd.exe"
            
            self.output_console.clear()
            self.progress_card.reset()
            self.output_console.append(f"═══════════════════════════════════════")
            self.output_console.append(f"📦 SCUM Server Installation")
            self.output_console.append(f"═══════════════════════════════════════")
            self.output_console.append(f"App ID: 3792580")
            self.output_console.append(f"Login: anonymous")
            self.output_console.append(f"Server path: {server_path}")
            self.output_console.append(f"═══════════════════════════════════════")
            self.output_console.append("")
            self.output_console.append("Starting server installation...")
            
            def task():
                def safe_output(text):
                    self.after(0, lambda t=text: self.output_console.append(t))
                
                success = self.steamcmd_manager.install_server(
                    progress_callback=self._progress_callback,
                    output_callback=safe_output
                )
                
                # Update status after completion
                self.after(100, self._check_installation_status)
                
                if success:
                    self.after(0, lambda: self.output_console.append(""))
                    self.after(0, lambda: self.output_console.append("═" * 50))
                    self.after(0, lambda: self.output_console.append("✅ Server installed successfully!"))
                    self.after(0, lambda: self.output_console.append("═" * 50))
                else:
                    self.after(0, lambda: self.output_console.append(""))
                    self.after(0, lambda: self.output_console.append("═" * 50))
                    self.after(0, lambda: self.output_console.append("❌ Server installation failed!"))
                    self.after(0, lambda: self.output_console.append("═" * 50))
            
            threading.Thread(target=task, daemon=True).start()
    
    def _update_server(self):
        """Update SCUM server"""
        self._install_server()  # Same as install with validate
    
    def _verify_server(self):
        """Verify server files"""
        self._install_server()  # Same as install with validate


class SettingsPage(ctk.CTkFrame):
    """Server settings page"""
    
    def __init__(self, master, app_config: AppConfig, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.config = app_config
        
        self.grid_columnconfigure(0, weight=1)
        
        self._create_header()
        self._create_settings()
    
    def _create_header(self):
        """Create page header"""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=30, pady=(30, 20))
        
        ctk.CTkLabel(
            header,
            text="⚙️  Server Settings",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=THEME["text_primary"]
        ).pack(side="left")
        
        GlowButton(
            header,
            text="💾  Save Settings",
            command=self._save_settings,
            color="primary",
            width=140
        ).pack(side="right")
    
    def _create_settings(self):
        """Create settings form"""
        # Create scrollable frame
        scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_fg_color=THEME["bg_medium"],
            scrollbar_button_color=THEME["border_color"]
        )
        scroll.grid(row=1, column=0, sticky="nsew", padx=30, pady=10)
        scroll.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        settings = self.config.get("server_settings", {})
        
        # Network Section
        network_section = ctk.CTkFrame(scroll, fg_color=THEME["bg_medium"], corner_radius=12)
        network_section.pack(fill="x", pady=10)
        
        SectionHeader(network_section, "🌐 Network Settings").pack(fill="x", padx=20, pady=(15, 15))
        
        self.max_players = SettingEntry(
            network_section,
            label="Max Players:",
            default=str(settings.get("max_players", 64)),
            placeholder="64"
        )
        self.max_players.pack(fill="x", padx=20, pady=5)
        
        self.server_port = SettingEntry(
            network_section,
            label="Server Port:",
            default=str(settings.get("server_port", 7042)),
            placeholder="7042"
        )
        self.server_port.pack(fill="x", padx=20, pady=5)
        
        self.query_port = SettingEntry(
            network_section,
            label="Query Port:",
            default=str(settings.get("query_port", 27015)),
            placeholder="27015"
        )
        self.query_port.pack(fill="x", padx=20, pady=5)
        
        self.steam_port = SettingEntry(
            network_section,
            label="Steam Port:",
            default=str(settings.get("steam_port", 7043)),
            placeholder="7043"
        )
        self.steam_port.pack(fill="x", padx=20, pady=(5, 20))
        
        # Security Section
        security_section = ctk.CTkFrame(scroll, fg_color=THEME["bg_medium"], corner_radius=12)
        security_section.pack(fill="x", pady=10)
        
        SectionHeader(security_section, "🛡️ Security").pack(fill="x", padx=20, pady=(15, 15))
        
        self.enable_vac = SettingSwitch(
            security_section,
            label="Enable VAC:",
            default=settings.get("enable_vac", True)
        )
        self.enable_vac.pack(fill="x", padx=20, pady=5)
        
        self.enable_battleye = SettingSwitch(
            security_section,
            label="Enable BattlEye:",
            default=settings.get("enable_battleye", True)
        )
        self.enable_battleye.pack(fill="x", padx=20, pady=(5, 20))
        
        # Manager Settings Section
        manager_section = ctk.CTkFrame(scroll, fg_color=THEME["bg_medium"], corner_radius=12)
        manager_section.pack(fill="x", pady=10)
        
        SectionHeader(manager_section, "🔧 Manager Settings").pack(fill="x", padx=20, pady=(15, 15))
        
        self.auto_restart = SettingSwitch(
            manager_section,
            label="Auto Restart on Crash:",
            default=self.config.get("auto_restart", False)
        )
        self.auto_restart.pack(fill="x", padx=20, pady=5)
        
        self.auto_update = SettingSwitch(
            manager_section,
            label="Auto Update Server:",
            default=self.config.get("auto_update", False)
        )
        self.auto_update.pack(fill="x", padx=20, pady=5)
        
        # Scheduled Auto Restart
        self.scheduled_restart_enabled = SettingSwitch(
            manager_section,
            label="Scheduled Auto Restart:",
            default=self.config.get("scheduled_restart_enabled", False)
        )
        self.scheduled_restart_enabled.pack(fill="x", padx=20, pady=(10, 5))
        
        # Add callback to update display when enabled changes
        def on_enabled_change():
            self.after(100, lambda: self.master._update_next_restart_time() if hasattr(self.master, '_update_next_restart_time') else None)
        self.scheduled_restart_enabled.switch.configure(command=on_enabled_change)
        
        self.restart_interval = SliderSetting(
            manager_section,
            "Restart Interval:",
            1, 24,
            self.config.get("restart_interval_hours", 6),
            1, " hours"
        )
        self.restart_interval.pack(fill="x", padx=20, pady=5)
        
        # Add callback to update display when interval changes
        def on_interval_change(value):
            self.after(100, lambda: self.master._update_next_restart_time() if hasattr(self.master, '_update_next_restart_time') else None)
        self.restart_interval.slider.configure(command=on_interval_change)
        
        # Next restart time display
        self.next_restart_label = ctk.CTkLabel(
            manager_section,
            text="Next restart: Not scheduled",
            font=ctk.CTkFont(size=11),
            text_color=THEME["text_muted"]
        )
        self.next_restart_label.pack(anchor="w", padx=20, pady=(5, 20))
        
        # Update next restart time when page is shown
        self.after(100, lambda: self.master._update_next_restart_time() if hasattr(self.master, '_update_next_restart_time') else None)
    
    def _save_settings(self):
        """Save all settings"""
        try:
            # Server settings
            self.config.set_server_setting("max_players", int(self.max_players.get()))
            self.config.set_server_setting("server_port", int(self.server_port.get()))
            self.config.set_server_setting("query_port", int(self.query_port.get()))
            self.config.set_server_setting("steam_port", int(self.steam_port.get()))
            self.config.set_server_setting("enable_vac", self.enable_vac.get())
            self.config.set_server_setting("enable_battleye", self.enable_battleye.get())
            
            # Manager settings
            self.config.set("auto_restart", self.auto_restart.get())
            self.config.set("auto_update", self.auto_update.get())
            self.config.set("scheduled_restart_enabled", self.scheduled_restart_enabled.get())
            self.config.set("restart_interval_hours", int(self.restart_interval.get()))
            
            # Update next restart time display
            if hasattr(self.master, '_update_next_restart_time'):
                self.master._update_next_restart_time()
            
            messagebox.showinfo("Success", "Settings saved successfully!")
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid value: {str(e)}")


class BackupPage(ctk.CTkFrame):
    """Backup management page"""
    
    def __init__(self, master, app_config: AppConfig, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.config = app_config
        self.backup_manager = None
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        self._create_header()
        self._create_backup_controls()
        self._create_backup_list()
    
    def _create_header(self):
        """Create page header"""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=30, pady=(30, 20))
        
        ctk.CTkLabel(
            header,
            text="💾  Backup Management",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=THEME["text_primary"]
        ).pack(side="left")
    
    def _create_backup_controls(self):
        """Create backup controls section"""
        section = ctk.CTkFrame(self, fg_color=THEME["bg_medium"], corner_radius=12)
        section.grid(row=1, column=0, sticky="ew", padx=30, pady=10)
        section.grid_columnconfigure(1, weight=1)
        
        SectionHeader(section, "🔧 Actions").grid(row=0, column=0, columnspan=3, sticky="ew", padx=20, pady=(15, 15))
        
        # Backup path
        ctk.CTkLabel(
            section,
            text="Backup Path:",
            font=ctk.CTkFont(size=13),
            text_color=THEME["text_secondary"]
        ).grid(row=1, column=0, sticky="w", padx=20, pady=5)
        
        self.backup_path_entry = ctk.CTkEntry(
            section,
            height=36,
            fg_color=THEME["bg_dark"],
            border_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=13)
        )
        self.backup_path_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=5)
        self.backup_path_entry.insert(0, self.config.get("backup_path", ""))
        
        OutlineButton(
            section,
            text="Browse",
            command=self._browse_backup_path,
            width=80,
            height=36
        ).grid(row=1, column=2, padx=(0, 20), pady=5)
        
        # Buttons
        btn_frame = ctk.CTkFrame(section, fg_color="transparent")
        btn_frame.grid(row=2, column=0, columnspan=3, sticky="w", padx=20, pady=(10, 20))
        
        GlowButton(
            btn_frame,
            text="📦  Create Backup",
            command=self._create_backup,
            color="primary",
            width=160
        ).pack(side="left", padx=5)
        
        OutlineButton(
            btn_frame,
            text="🔄  Refresh List",
            command=self._refresh_backup_list,
            width=140
        ).pack(side="left", padx=5)
    
    def _create_backup_list(self):
        """Create backup list section"""
        section = ctk.CTkFrame(self, fg_color=THEME["bg_medium"], corner_radius=12)
        section.grid(row=2, column=0, sticky="nsew", padx=30, pady=10)
        section.grid_columnconfigure(0, weight=1)
        section.grid_rowconfigure(1, weight=1)
        
        SectionHeader(section, "📋 Available Backups").grid(row=0, column=0, sticky="ew", padx=20, pady=(15, 15))
        
        # Backup list
        self.backup_list = ctk.CTkScrollableFrame(
            section,
            fg_color=THEME["bg_dark"],
            corner_radius=8
        )
        self.backup_list.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.backup_list.grid_columnconfigure(0, weight=1)
    
    def set_backup_manager(self, manager):
        """Set backup manager"""
        self.backup_manager = manager
        self._refresh_backup_list()
    
    def _browse_backup_path(self):
        """Browse for backup directory"""
        path = filedialog.askdirectory()
        if path:
            self.backup_path_entry.delete(0, "end")
            self.backup_path_entry.insert(0, path)
            self.config.set("backup_path", path)
            
            if self.backup_manager:
                self.backup_manager.backup_path = Path(path)
    
    def _create_backup(self):
        """Create a new backup"""
        if self.backup_manager:
            def task():
                result = self.backup_manager.create_backup()
                if result:
                    self.after(0, lambda: messagebox.showinfo("Success", f"Backup created: {result}"))
                    self.after(0, self._refresh_backup_list)
                else:
                    self.after(0, lambda: messagebox.showerror("Error", "Failed to create backup!"))
            
            threading.Thread(target=task, daemon=True).start()
    
    def _refresh_backup_list(self):
        """Refresh the backup list"""
        # Clear current list
        for widget in self.backup_list.winfo_children():
            widget.destroy()
        
        if self.backup_manager:
            backups = self.backup_manager.list_backups()
            
            if not backups:
                ctk.CTkLabel(
                    self.backup_list,
                    text="No backups found",
                    font=ctk.CTkFont(size=13),
                    text_color=THEME["text_secondary"]
                ).pack(pady=20)
            else:
                for backup in backups:
                    self._add_backup_item(backup)
    
    def _add_backup_item(self, backup: dict):
        """Add a backup item to the list"""
        item_frame = ctk.CTkFrame(self.backup_list, fg_color=THEME["bg_light"], corner_radius=8)
        item_frame.pack(fill="x", pady=5, padx=5)
        item_frame.grid_columnconfigure(0, weight=1)
        
        # Info
        info_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        info_frame.grid(row=0, column=0, sticky="w", padx=15, pady=10)
        
        ctk.CTkLabel(
            info_frame,
            text=backup["name"],
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=THEME["text_primary"]
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            info_frame,
            text=f"Size: {backup['size_mb']:.2f} MB | Created: {backup['created'].strftime('%Y-%m-%d %H:%M')}",
            font=ctk.CTkFont(size=11),
            text_color=THEME["text_secondary"]
        ).pack(anchor="w")
        
        # Actions
        actions_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        actions_frame.grid(row=0, column=1, sticky="e", padx=15, pady=10)
        
        OutlineButton(
            actions_frame,
            text="Restore",
            command=lambda p=backup["path"]: self._restore_backup(p),
            width=80,
            height=32,
            color="warning"
        ).pack(side="left", padx=5)
        
        OutlineButton(
            actions_frame,
            text="Delete",
            command=lambda p=backup["path"]: self._delete_backup(p),
            width=80,
            height=32,
            color="error"
        ).pack(side="left", padx=5)
    
    def _restore_backup(self, path: str):
        """Restore a backup"""
        if messagebox.askyesno("Confirm", "Are you sure you want to restore this backup?\nThis will overwrite current save data!"):
            if self.backup_manager:
                if self.backup_manager.restore_backup(path):
                    messagebox.showinfo("Success", "Backup restored successfully!")
                else:
                    messagebox.showerror("Error", "Failed to restore backup!")
    
    def _delete_backup(self, path: str):
        """Delete a backup"""
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this backup?"):
            if self.backup_manager:
                if self.backup_manager.delete_backup(path):
                    self._refresh_backup_list()
                else:
                    messagebox.showerror("Error", "Failed to delete backup!")


class AboutPage(ctk.CTkFrame):
    """About page"""
    
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self._create_content()
    
    def _create_content(self):
        """Create about content"""
        # Center frame
        center = ctk.CTkFrame(self, fg_color="transparent")
        center.place(relx=0.5, rely=0.5, anchor="center")
        
        # Logo/Title
        ctk.CTkLabel(
            center,
            text="⚔️",
            font=ctk.CTkFont(size=64)
        ).pack(pady=10)
        
        ctk.CTkLabel(
            center,
            text="SCUM Server Manager",
            font=ctk.CTkFont(family="Segoe UI", size=32, weight="bold"),
            text_color=THEME["accent_primary"]
        ).pack(pady=5)
        
        ctk.CTkLabel(
            center,
            text="Version 1.0.0",
            font=ctk.CTkFont(size=16),
            text_color=THEME["text_secondary"]
        ).pack(pady=5)
        
        # Description
        desc = ctk.CTkFrame(center, fg_color=THEME["bg_medium"], corner_radius=12)
        desc.pack(pady=30, padx=20, fill="x")
        
        ctk.CTkLabel(
            desc,
            text="A modern server management tool for SCUM Dedicated Servers.\n\n"
                 "Features:\n"
                 "• Easy server installation via SteamCMD\n"
                 "• One-click start/stop/restart\n"
                 "• Configuration editor\n"
                 "• Automatic backups\n"
                 "• Real-time console output\n"
                 "• Resource monitoring",
            font=ctk.CTkFont(size=14),
            text_color=THEME["text_secondary"],
            justify="left"
        ).pack(padx=30, pady=20)
        
        # Credits
        ctk.CTkLabel(
            center,
            text="Built with ❤️ using Python & CustomTkinter",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_muted"]
        ).pack(pady=20)
