"""
Logs & Feeds Page for SCUM Server Manager
Real-time logs viewer with filtering capabilities
"""
import customtkinter as ctk
from pathlib import Path
from datetime import datetime
from typing import Callable, List, Optional
import threading
import time
import re
import os

from config import THEME, AppConfig
from gui.components import GlowButton, OutlineButton, SectionHeader


class LogEntry:
    """Represents a single log entry"""
    
    def __init__(self, timestamp: datetime, category: str, message: str, 
                 player: str = None, extra_data: dict = None):
        self.timestamp = timestamp
        self.category = category  # kill, chat, admin, gameplay, system
        self.message = message
        self.player = player
        self.extra_data = extra_data or {}
    
    def __str__(self):
        time_str = self.timestamp.strftime("%H:%M:%S")
        if self.player:
            return f"[{time_str}] [{self.player}] {self.message}"
        return f"[{time_str}] {self.message}"


class FeedPanel(ctk.CTkFrame):
    """Individual feed panel with filtering"""
    
    def __init__(self, master, title: str, icon: str, color: str, **kwargs):
        super().__init__(master, fg_color=THEME["bg_medium"], corner_radius=12, **kwargs)
        
        self.title = title
        self.icon = icon
        self.accent_color = color
        self.entries: List[LogEntry] = []
        self.max_entries = 500
        self.paused = False
        self.filter_text = ""
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        self._create_header()
        self._create_toolbar()
        self._create_log_view()
    
    def _create_header(self):
        """Create panel header"""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))
        
        # Icon and title
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left")
        
        ctk.CTkLabel(
            title_frame,
            text=self.icon,
            font=ctk.CTkFont(size=20)
        ).pack(side="left", padx=(0, 8))
        
        ctk.CTkLabel(
            title_frame,
            text=self.title,
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=self.accent_color
        ).pack(side="left")
        
        # Entry count
        self.count_label = ctk.CTkLabel(
            header,
            text="0 entries",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_muted"]
        )
        self.count_label.pack(side="right")
    
    def _create_toolbar(self):
        """Create toolbar with controls"""
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.grid(row=1, column=0, sticky="ew", padx=15, pady=5)
        toolbar.grid_columnconfigure(0, weight=1)
        
        # Search/Filter
        self.search_entry = ctk.CTkEntry(
            toolbar,
            placeholder_text="🔍 Filter logs...",
            height=32,
            fg_color=THEME["bg_dark"],
            border_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=12)
        )
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", self._on_filter_change)
        
        # Buttons
        btn_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        btn_frame.grid(row=0, column=1, sticky="e")
        
        self.pause_btn = ctk.CTkButton(
            btn_frame,
            text="⏸",
            width=32,
            height=32,
            fg_color=THEME["bg_light"],
            hover_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=14),
            command=self._toggle_pause
        )
        self.pause_btn.pack(side="left", padx=2)
        
        ctk.CTkButton(
            btn_frame,
            text="🗑",
            width=32,
            height=32,
            fg_color=THEME["bg_light"],
            hover_color=THEME["accent_error"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=14),
            command=self.clear
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            btn_frame,
            text="💾",
            width=32,
            height=32,
            fg_color=THEME["bg_light"],
            hover_color=THEME["accent_primary"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=14),
            command=self._export_logs
        ).pack(side="left", padx=2)
    
    def _create_log_view(self):
        """Create log text view"""
        self.log_view = ctk.CTkTextbox(
            self,
            fg_color=THEME["bg_dark"],
            text_color=self.accent_color,
            font=ctk.CTkFont(family="Consolas", size=12),
            corner_radius=8,
            border_width=1,
            border_color=THEME["border_color"],
            wrap="word"
        )
        self.log_view.grid(row=2, column=0, sticky="nsew", padx=15, pady=(5, 15))
        self.log_view.configure(state="disabled")
    
    def add_entry(self, entry: LogEntry):
        """Add a log entry"""
        if self.paused:
            return
        
        self.entries.append(entry)
        
        # Trim old entries
        if len(self.entries) > self.max_entries:
            self.entries = self.entries[-self.max_entries:]
        
        # Check filter
        if self.filter_text and self.filter_text.lower() not in str(entry).lower():
            return
        
        # Add to view
        self._append_to_view(entry)
        self._update_count()
    
    def _append_to_view(self, entry: LogEntry):
        """Append entry to text view"""
        self.log_view.configure(state="normal")
        
        # Format entry
        time_str = entry.timestamp.strftime("%H:%M:%S")
        
        if entry.player:
            text = f"[{time_str}] [{entry.player}] {entry.message}\n"
        else:
            text = f"[{time_str}] {entry.message}\n"
        
        self.log_view.insert("end", text)
        self.log_view.see("end")
        self.log_view.configure(state="disabled")
    
    def _on_filter_change(self, event=None):
        """Handle filter text change"""
        self.filter_text = self.search_entry.get()
        self._refresh_view()
    
    def _refresh_view(self):
        """Refresh the log view with current filter"""
        self.log_view.configure(state="normal")
        self.log_view.delete("1.0", "end")
        
        for entry in self.entries:
            if self.filter_text and self.filter_text.lower() not in str(entry).lower():
                continue
            
            time_str = entry.timestamp.strftime("%H:%M:%S")
            if entry.player:
                text = f"[{time_str}] [{entry.player}] {entry.message}\n"
            else:
                text = f"[{time_str}] {entry.message}\n"
            
            self.log_view.insert("end", text)
        
        self.log_view.see("end")
        self.log_view.configure(state="disabled")
        self._update_count()
    
    def _toggle_pause(self):
        """Toggle pause state"""
        self.paused = not self.paused
        if self.paused:
            self.pause_btn.configure(text="▶", fg_color=THEME["accent_warning"])
        else:
            self.pause_btn.configure(text="⏸", fg_color=THEME["bg_light"])
    
    def clear(self):
        """Clear all entries"""
        self.entries.clear()
        self.log_view.configure(state="normal")
        self.log_view.delete("1.0", "end")
        self.log_view.configure(state="disabled")
        self._update_count()
    
    def _update_count(self):
        """Update entry count label"""
        visible = len([e for e in self.entries 
                      if not self.filter_text or self.filter_text.lower() in str(e).lower()])
        total = len(self.entries)
        
        if self.filter_text:
            self.count_label.configure(text=f"{visible}/{total} entries")
        else:
            self.count_label.configure(text=f"{total} entries")
    
    def _export_logs(self):
        """Export logs to file"""
        from tkinter import filedialog
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfilename=f"{self.title.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        
        if filename:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(f"=== {self.title} Export ===\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total entries: {len(self.entries)}\n")
                f.write("=" * 50 + "\n\n")
                
                for entry in self.entries:
                    f.write(str(entry) + "\n")


class LogsPage(ctk.CTkFrame):
    """Logs & Feeds page with multiple feed types"""
    
    def __init__(self, master, app_config: AppConfig, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.config = app_config
        self.server_process = None
        self.discord_bot = None
        self._log_monitor_running = False
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self._create_header()
        self._create_tabs()
        self._create_feeds()
    
    def _create_header(self):
        """Create page header"""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=30, pady=(30, 10))
        
        ctk.CTkLabel(
            header,
            text="📋  Logs & Feeds",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=THEME["text_primary"]
        ).pack(side="left")
        
        # Status indicator
        self.status_frame = ctk.CTkFrame(
            header,
            fg_color=THEME["bg_medium"],
            corner_radius=15
        )
        self.status_frame.pack(side="right")
        
        self.status_dot = ctk.CTkLabel(
            self.status_frame,
            text="●",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_muted"]
        )
        self.status_dot.pack(side="left", padx=(12, 5), pady=8)
        
        self.status_text = ctk.CTkLabel(
            self.status_frame,
            text="Not Monitoring",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_secondary"]
        )
        self.status_text.pack(side="left", padx=(0, 12), pady=8)
    
    def _create_tabs(self):
        """Create tab buttons"""
        tabs_frame = ctk.CTkFrame(self, fg_color="transparent")
        tabs_frame.grid(row=0, column=0, sticky="e", padx=30, pady=(30, 10))
        
        # View mode buttons
        self.view_mode = ctk.StringVar(value="split")
        
        modes = [
            ("Split View", "split"),
            ("All Logs", "all"),
            ("Kill Feed", "kill"),
            ("Chat", "chat"),
            ("Admin", "admin"),
            ("Gameplay", "gameplay"),
        ]
        
        for text, mode in modes:
            btn = ctk.CTkButton(
                tabs_frame,
                text=text,
                width=80,
                height=30,
                fg_color=THEME["bg_light"] if mode != "split" else THEME["accent_primary"],
                hover_color=THEME["border_color"],
                text_color=THEME["bg_dark"] if mode == "split" else THEME["text_secondary"],
                font=ctk.CTkFont(size=12),
                corner_radius=6,
                command=lambda m=mode: self._switch_view(m)
            )
            btn.pack(side="left", padx=2)
            setattr(self, f"tab_{mode}", btn)
    
    def _create_feeds(self):
        """Create feed panels"""
        # Container for feeds
        self.feeds_container = ctk.CTkFrame(self, fg_color="transparent")
        self.feeds_container.grid(row=1, column=0, sticky="nsew", padx=30, pady=10)
        
        # Configure grid with uniform sizing for equal distribution
        self.feeds_container.grid_columnconfigure(0, weight=1, uniform="feed_col")
        self.feeds_container.grid_columnconfigure(1, weight=1, uniform="feed_col")
        self.feeds_container.grid_rowconfigure(0, weight=1, uniform="feed_row")
        self.feeds_container.grid_rowconfigure(1, weight=1, uniform="feed_row")
        
        # Create individual feeds
        self.feeds = {}
        
        # All Logs (system)
        self.feeds["all"] = FeedPanel(
            self.feeds_container,
            "All Logs",
            "📜",
            THEME["text_primary"]
        )
        
        # Kill Feed
        self.feeds["kill"] = FeedPanel(
            self.feeds_container,
            "Kill Feed",
            "💀",
            THEME["accent_error"]
        )
        
        # Chat Feed
        self.feeds["chat"] = FeedPanel(
            self.feeds_container,
            "Chat Feed",
            "💬",
            THEME["accent_primary"]
        )
        
        # Admin Feed
        self.feeds["admin"] = FeedPanel(
            self.feeds_container,
            "Admin Feed",
            "🛡️",
            THEME["accent_warning"]
        )
        
        # Gameplay Feed
        self.feeds["gameplay"] = FeedPanel(
            self.feeds_container,
            "Gameplay Feed",
            "🎮",
            THEME["accent_secondary"]
        )
        
        # Default: Split view
        self._switch_view("split")
    
    def _switch_view(self, mode: str):
        """Switch view mode"""
        self.view_mode.set(mode)
        
        # Update tab button colors
        for m in ["split", "all", "kill", "chat", "admin", "gameplay"]:
            btn = getattr(self, f"tab_{m}", None)
            if btn:
                if m == mode:
                    btn.configure(fg_color=THEME["accent_primary"], text_color=THEME["bg_dark"])
                else:
                    btn.configure(fg_color=THEME["bg_light"], text_color=THEME["text_secondary"])
        
        # Hide all feeds first
        for feed in self.feeds.values():
            feed.grid_forget()
        
        # Show feeds based on mode
        if mode == "split":
            # Reset grid configuration for 2x2 layout
            self.feeds_container.grid_columnconfigure(0, weight=1, uniform="feed_col")
            self.feeds_container.grid_columnconfigure(1, weight=1, uniform="feed_col")
            self.feeds_container.grid_rowconfigure(0, weight=1, uniform="feed_row")
            self.feeds_container.grid_rowconfigure(1, weight=1, uniform="feed_row")
            
            # 2x2 grid layout
            self.feeds["kill"].grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
            self.feeds["chat"].grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
            self.feeds["admin"].grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
            self.feeds["gameplay"].grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
        else:
            # Reset grid configuration for single view
            self.feeds_container.grid_columnconfigure(0, weight=1, uniform="")
            self.feeds_container.grid_columnconfigure(1, weight=0, uniform="")
            self.feeds_container.grid_rowconfigure(0, weight=1, uniform="")
            self.feeds_container.grid_rowconfigure(1, weight=0, uniform="")
            
            # Single feed full width
            self.feeds[mode].grid(row=0, column=0, rowspan=2, columnspan=2, sticky="nsew", padx=5, pady=5)
    
    def set_server_process(self, server_process):
        """Set server process for log monitoring"""
        self.server_process = server_process
        
        if server_process:
            server_process.add_output_callback(self._on_server_output)
            server_process.add_status_callback(self._on_status_change)
    
    def set_discord_bot(self, discord_bot):
        """Set Discord bot for notifications"""
        self.discord_bot = discord_bot
    
    def _on_status_change(self, status: str, data: dict):
        """Handle server status change"""
        if status == "running":
            self.status_dot.configure(text_color=THEME["success"])
            self.status_text.configure(text="Monitoring Active")
            self._log_monitor_running = True
        else:
            self.status_dot.configure(text_color=THEME["text_muted"])
            self.status_text.configure(text="Not Monitoring")
            self._log_monitor_running = False
    
    def _on_server_output(self, text: str):
        """Process server output and categorize"""
        entry = self._parse_log_line(text)
        
        if entry:
            # Add to specific feed
            if entry.category in self.feeds:
                self.feeds[entry.category].add_entry(entry)
            
            # Also add to all logs
            self.feeds["all"].add_entry(entry)
            
            # Send to Discord if enabled
            self._send_to_discord(entry)
    
    def _parse_log_line(self, line: str) -> Optional[LogEntry]:
        """Parse a log line and categorize it"""
        timestamp = datetime.now()
        
        # Remove any existing timestamp from the line
        line = re.sub(r'^\[\d{2}:\d{2}:\d{2}\]\s*', '', line.strip())
        
        if not line:
            return None
        
        # Kill patterns
        kill_patterns = [
            r'(.+?) killed (.+?) with (.+)',
            r'(.+?) was killed by (.+)',
            r'(.+?) died',
            r'(.+?) committed suicide',
            r'(.+?) bled out',
        ]
        
        for pattern in kill_patterns:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                return LogEntry(timestamp, "kill", line, match.group(1))
        
        # Chat patterns
        chat_patterns = [
            r'\[Global\]\s*(.+?):\s*(.+)',
            r'\[Local\]\s*(.+?):\s*(.+)',
            r'\[Squad\]\s*(.+?):\s*(.+)',
            r'(.+?) says:\s*(.+)',
        ]
        
        for pattern in chat_patterns:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                return LogEntry(timestamp, "chat", match.group(2), match.group(1))
        
        # Admin patterns
        admin_patterns = [
            r'Admin (.+?) (kicked|banned|teleported|spawned)',
            r'\[Admin\]',
            r'RCON',
            r'admin command',
            r'moderator',
        ]
        
        for pattern in admin_patterns:
            if re.search(pattern, line, re.IGNORECASE):
                return LogEntry(timestamp, "admin", line)
        
        # Gameplay patterns
        gameplay_patterns = [
            r'(.+?) (looted|crafted|built|destroyed)',
            r'Cargo drop',
            r'Trader',
            r'Event',
            r'Horde',
            r'(.+?) (connected|disconnected)',
            r'(.+?) joined',
            r'(.+?) left',
            r'Vehicle',
            r'Base',
        ]
        
        for pattern in gameplay_patterns:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                player = match.group(1) if match.lastindex and match.lastindex >= 1 else None
                return LogEntry(timestamp, "gameplay", line, player)
        
        # Default to all/system logs
        return LogEntry(timestamp, "all", line)
    
    def _send_to_discord(self, entry: LogEntry):
        """Send log entry to Discord"""
        if not self.discord_bot:
            return
        
        try:
            if entry.category == "kill":
                # Parse kill message
                self.discord_bot.send_kill(
                    entry.player or "Unknown",
                    "Unknown",  # Would need better parsing
                    None
                )
            elif entry.category == "chat":
                self.discord_bot.send_chat(
                    entry.player or "Unknown",
                    entry.message
                )
            elif entry.category == "admin":
                self.discord_bot.send_admin(entry.message)
            elif entry.category == "gameplay":
                # Check for player connect/disconnect
                if "connected" in entry.message.lower() or "joined" in entry.message.lower():
                    self.discord_bot.send_player_join(entry.player or "Unknown")
                elif "disconnected" in entry.message.lower() or "left" in entry.message.lower():
                    self.discord_bot.send_player_leave(entry.player or "Unknown")
                else:
                    self.discord_bot.send_gameplay(entry.message, player=entry.player)
        except Exception:
            pass  # Silently fail Discord notifications
    
    def add_test_entries(self):
        """Add test entries for demonstration"""
        test_entries = [
            ("kill", "Player1 killed Player2 with AK-47", "Player1"),
            ("kill", "Player3 was killed by zombie", "Player3"),
            ("chat", "Hello everyone!", "Player1"),
            ("chat", "GG!", "Player2"),
            ("admin", "[Admin] Player1 was kicked for cheating", None),
            ("admin", "RCON command executed: restart", None),
            ("gameplay", "Player1 connected", "Player1"),
            ("gameplay", "Cargo drop incoming at A3", None),
            ("gameplay", "Player2 built a base", "Player2"),
            ("gameplay", "Trader is now available", None),
        ]
        
        for category, message, player in test_entries:
            entry = LogEntry(datetime.now(), category, message, player)
            if category in self.feeds:
                self.feeds[category].add_entry(entry)
            self.feeds["all"].add_entry(entry)


class NotificationManager:
    """Manages desktop notifications for important events"""
    
    def __init__(self, config: AppConfig):
        self.config = config
        self.enabled = True
        self.callbacks = []
    
    def add_callback(self, callback: Callable):
        """Add notification callback"""
        self.callbacks.append(callback)
    
    def notify(self, title: str, message: str, category: str = "info"):
        """Send a notification"""
        if not self.enabled:
            return
        
        for callback in self.callbacks:
            try:
                callback(title, message, category)
            except Exception:
                pass
        
        # Could also integrate with Windows toast notifications here
        # using win10toast or similar library
