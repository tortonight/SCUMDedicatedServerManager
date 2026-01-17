"""
Discord Integration Page for SCUM Server Manager
Configure Discord webhook notifications
"""
import customtkinter as ctk
import threading
from tkinter import messagebox

from config import THEME, AppConfig
from gui.components import (
    GlowButton, OutlineButton, SectionHeader,
    SettingEntry, SettingSwitch
)
from discord_bot import DiscordBot


class WebhookEntry(ctk.CTkFrame):
    """Webhook URL entry with test button"""
    
    def __init__(self, master, label: str, icon: str, color: str,
                 default: str = "", test_callback=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.test_callback = test_callback
        self.feed_type = label.lower().replace(" ", "_").replace("feed", "").strip("_")
        
        self.grid_columnconfigure(1, weight=1)
        
        # Icon and Label
        label_frame = ctk.CTkFrame(self, fg_color="transparent", width=160)
        label_frame.grid(row=0, column=0, sticky="w")
        label_frame.grid_propagate(False)
        
        ctk.CTkLabel(
            label_frame,
            text=f"{icon} {label}:",
            font=ctk.CTkFont(size=13),
            text_color=color,
            anchor="w"
        ).pack(side="left")
        
        # Entry
        self.entry = ctk.CTkEntry(
            self,
            height=36,
            fg_color=THEME["bg_dark"],
            border_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            placeholder_text="https://discord.com/api/webhooks/...",
            font=ctk.CTkFont(size=12)
        )
        self.entry.grid(row=0, column=1, sticky="ew", padx=10)
        if default:
            self.entry.insert(0, default)
        
        # Test button
        self.test_btn = ctk.CTkButton(
            self,
            text="Test",
            width=60,
            height=36,
            fg_color=THEME["bg_light"],
            hover_color=color,
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=12),
            command=self._test_webhook
        )
        self.test_btn.grid(row=0, column=2)
    
    def _test_webhook(self):
        """Test the webhook"""
        url = self.entry.get().strip()
        if not url:
            messagebox.showwarning("Warning", "Please enter a webhook URL first!")
            return
        
        if self.test_callback:
            # Show loading
            self.test_btn.configure(text="...", state="disabled")
            
            def test():
                success = self.test_callback(url, self.feed_type)
                self.after(0, lambda: self._on_test_complete(success))
            
            threading.Thread(target=test, daemon=True).start()
    
    def _on_test_complete(self, success: bool):
        """Handle test completion"""
        self.test_btn.configure(text="Test", state="normal")
        
        if success:
            messagebox.showinfo("Success", "✅ Webhook test successful!\nCheck your Discord channel.")
        else:
            messagebox.showerror("Error", "❌ Webhook test failed!\nPlease check the URL.")
    
    def get(self) -> str:
        """Get webhook URL"""
        return self.entry.get().strip()
    
    def set(self, value: str):
        """Set webhook URL"""
        self.entry.delete(0, "end")
        if value:
            self.entry.insert(0, value)


class FeedToggle(ctk.CTkFrame):
    """Feed enable/disable toggle with icon"""
    
    def __init__(self, master, label: str, icon: str, color: str,
                 default: bool = True, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        # Icon and Label
        ctk.CTkLabel(
            self,
            text=f"{icon} {label}",
            font=ctk.CTkFont(size=13),
            text_color=color,
            width=150,
            anchor="w"
        ).pack(side="left")
        
        # Switch
        self.switch = ctk.CTkSwitch(
            self,
            text="",
            fg_color=THEME["bg_dark"],
            progress_color=color,
            button_color=THEME["text_primary"],
            button_hover_color=color,
            width=40
        )
        self.switch.pack(side="left", padx=10)
        if default:
            self.switch.select()
    
    def get(self) -> bool:
        """Get switch state"""
        return self.switch.get() == 1
    
    def set(self, value: bool):
        """Set switch state"""
        if value:
            self.switch.select()
        else:
            self.switch.deselect()


class DiscordPage(ctk.CTkFrame):
    """Discord integration settings page"""
    
    def __init__(self, master, app_config: AppConfig, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.config = app_config
        self.discord_bot: DiscordBot = None
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self._create_header()
        self._create_settings()
    
    def _create_header(self):
        """Create page header"""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=30, pady=(30, 10))
        
        # Title
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left")
        
        ctk.CTkLabel(
            title_frame,
            text="🤖  Discord Integration",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=THEME["text_primary"]
        ).pack(side="left")
        
        # Status indicator
        self.status_frame = ctk.CTkFrame(
            header,
            fg_color=THEME["bg_medium"],
            corner_radius=15
        )
        self.status_frame.pack(side="right", padx=10)
        
        self.status_dot = ctk.CTkLabel(
            self.status_frame,
            text="●",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_muted"]
        )
        self.status_dot.pack(side="left", padx=(12, 5), pady=8)
        
        self.status_text = ctk.CTkLabel(
            self.status_frame,
            text="Not Connected",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_secondary"]
        )
        self.status_text.pack(side="left", padx=(0, 12), pady=8)
        
        # Save button
        GlowButton(
            header,
            text="💾  Save & Apply",
            command=self._save_settings,
            color="primary",
            width=140
        ).pack(side="right")
    
    def _create_settings(self):
        """Create settings form"""
        # Scrollable container
        scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_fg_color=THEME["bg_medium"],
            scrollbar_button_color=THEME["border_color"]
        )
        scroll.grid(row=1, column=0, sticky="nsew", padx=30, pady=10)
        scroll.grid_columnconfigure(0, weight=1)
        
        # === GENERAL SETTINGS ===
        self._create_general_section(scroll)
        
        # === WEBHOOK URLS ===
        self._create_webhooks_section(scroll)
        
        # === FEED TOGGLES ===
        self._create_feeds_section(scroll)
        
        # === MESSAGE OPTIONS ===
        self._create_options_section(scroll)
        
        # === HELP SECTION ===
        self._create_help_section(scroll)
    
    def _create_general_section(self, parent):
        """General settings section"""
        section = ctk.CTkFrame(parent, fg_color=THEME["bg_medium"], corner_radius=12)
        section.pack(fill="x", pady=8)
        
        SectionHeader(section, "⚙️ General Settings").pack(fill="x", padx=20, pady=(15, 10))
        
        # Server Status Display - Beautiful Cards
        status_container = ctk.CTkFrame(section, fg_color="transparent")
        status_container.pack(fill="x", padx=20, pady=(0, 10))
        status_container.grid_columnconfigure((0, 1, 2), weight=1, uniform="status_card")
        
        # === Server Status Card ===
        server_card = ctk.CTkFrame(status_container, fg_color=THEME["bg_dark"], corner_radius=10)
        server_card.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        ctk.CTkLabel(
            server_card,
            text="🖥️",
            font=ctk.CTkFont(size=28)
        ).pack(pady=(15, 5))
        
        self.server_status_dot = ctk.CTkLabel(
            server_card,
            text="●",
            font=ctk.CTkFont(size=20),
            text_color=THEME["text_muted"]
        )
        self.server_status_dot.pack()
        
        self.server_status_label = ctk.CTkLabel(
            server_card,
            text="Offline",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=THEME["text_muted"]
        )
        self.server_status_label.pack()
        
        ctk.CTkLabel(
            server_card,
            text="Server Status",
            font=ctk.CTkFont(size=11),
            text_color=THEME["text_secondary"]
        ).pack(pady=(2, 15))
        
        # === Players Online Card ===
        players_card = ctk.CTkFrame(status_container, fg_color=THEME["bg_dark"], corner_radius=10)
        players_card.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        
        ctk.CTkLabel(
            players_card,
            text="👥",
            font=ctk.CTkFont(size=28)
        ).pack(pady=(15, 5))
        
        self.players_count_label = ctk.CTkLabel(
            players_card,
            text="0",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=THEME["accent_primary"]
        )
        self.players_count_label.pack()
        
        self.players_max_label = ctk.CTkLabel(
            players_card,
            text="/ 64",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_secondary"]
        )
        self.players_max_label.pack()
        
        ctk.CTkLabel(
            players_card,
            text="Players Online",
            font=ctk.CTkFont(size=11),
            text_color=THEME["text_secondary"]
        ).pack(pady=(2, 15))
        
        # === Discord Bot Status Card ===
        bot_card = ctk.CTkFrame(status_container, fg_color=THEME["bg_dark"], corner_radius=10)
        bot_card.grid(row=0, column=2, sticky="nsew", padx=5, pady=5)
        
        ctk.CTkLabel(
            bot_card,
            text="🤖",
            font=ctk.CTkFont(size=28)
        ).pack(pady=(15, 5))
        
        self.bot_status_dot = ctk.CTkLabel(
            bot_card,
            text="●",
            font=ctk.CTkFont(size=20),
            text_color=THEME["text_muted"]
        )
        self.bot_status_dot.pack()
        
        self.bot_status_label = ctk.CTkLabel(
            bot_card,
            text="Disabled",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=THEME["text_muted"]
        )
        self.bot_status_label.pack()
        
        ctk.CTkLabel(
            bot_card,
            text="Discord Bot",
            font=ctk.CTkFont(size=11),
            text_color=THEME["text_secondary"]
        ).pack(pady=(2, 15))
        
        # Load existing settings
        settings = self.config.get("discord_settings", {})
        
        # Enable Discord
        self.enable_discord = SettingSwitch(
            section,
            "Enable Discord Notifications:",
            settings.get("enabled", False)
        )
        self.enable_discord.pack(fill="x", padx=20, pady=5)
        
        # Server name
        self.server_name = SettingEntry(
            section,
            "Server Name:",
            settings.get("server_name", "SCUM Server"),
            placeholder="Your server name"
        )
        self.server_name.pack(fill="x", padx=20, pady=(5, 15))
    
    def _create_webhooks_section(self, parent):
        """Webhook URLs section"""
        section = ctk.CTkFrame(parent, fg_color=THEME["bg_medium"], corner_radius=12)
        section.pack(fill="x", pady=8)
        
        SectionHeader(section, "🔗 Webhook URLs").pack(fill="x", padx=20, pady=(15, 10))
        
        # Info text
        ctk.CTkLabel(
            section,
            text="Create webhooks in your Discord server: Server Settings → Integrations → Webhooks",
            font=ctk.CTkFont(size=11),
            text_color=THEME["text_muted"]
        ).pack(fill="x", padx=20, pady=(0, 10))
        
        settings = self.config.get("discord_settings", {})
        
        # Webhook entries
        self.webhooks = {}
        
        feeds = [
            ("Kill Feed", "💀", THEME["accent_error"]),
            ("Chat Feed", "💬", THEME["accent_primary"]),
            ("Admin Feed", "🛡️", THEME["accent_warning"]),
            ("Gameplay Feed", "🎮", THEME["accent_secondary"]),
            ("Server Status", "🖥️", "#5865F2"),
        ]
        
        for label, icon, color in feeds:
            key = label.lower().replace(" ", "_").replace("_feed", "").replace("_status", "")
            
            webhook = WebhookEntry(
                section,
                label,
                icon,
                color,
                settings.get(f"{key}_webhook", ""),
                test_callback=self._test_webhook
            )
            webhook.pack(fill="x", padx=20, pady=5)
            self.webhooks[key] = webhook
        
        # Add bottom padding
        ctk.CTkFrame(section, fg_color="transparent", height=10).pack()
    
    def _create_feeds_section(self, parent):
        """Feed toggles section"""
        section = ctk.CTkFrame(parent, fg_color=THEME["bg_medium"], corner_radius=12)
        section.pack(fill="x", pady=8)
        
        SectionHeader(section, "📋 Enable/Disable Feeds").pack(fill="x", padx=20, pady=(15, 10))
        
        settings = self.config.get("discord_settings", {})
        
        # Create toggle grid
        toggles_frame = ctk.CTkFrame(section, fg_color="transparent")
        toggles_frame.pack(fill="x", padx=20, pady=(0, 15))
        toggles_frame.grid_columnconfigure((0, 1), weight=1)
        
        self.feed_toggles = {}
        
        feeds = [
            ("kill", "Kill Feed", "💀", THEME["accent_error"]),
            ("chat", "Chat Feed", "💬", THEME["accent_primary"]),
            ("admin", "Admin Feed", "🛡️", THEME["accent_warning"]),
            ("gameplay", "Gameplay Feed", "🎮", THEME["accent_secondary"]),
            ("server", "Server Status", "🖥️", "#5865F2"),
        ]
        
        for i, (key, label, icon, color) in enumerate(feeds):
            toggle = FeedToggle(
                toggles_frame,
                label,
                icon,
                color,
                settings.get(f"{key}_enabled", True)
            )
            toggle.grid(row=i // 2, column=i % 2, sticky="w", padx=10, pady=5)
            self.feed_toggles[key] = toggle
    
    def _create_options_section(self, parent):
        """Message options section"""
        section = ctk.CTkFrame(parent, fg_color=THEME["bg_medium"], corner_radius=12)
        section.pack(fill="x", pady=8)
        
        SectionHeader(section, "🎨 Message Options").pack(fill="x", padx=20, pady=(15, 10))
        
        settings = self.config.get("discord_settings", {})
        
        # Use embeds
        self.use_embeds = SettingSwitch(
            section,
            "Use Rich Embeds:",
            settings.get("use_embeds", True)
        )
        self.use_embeds.pack(fill="x", padx=20, pady=5)
        
        # Include timestamp
        self.include_timestamp = SettingSwitch(
            section,
            "Include Timestamp:",
            settings.get("include_timestamp", True)
        )
        self.include_timestamp.pack(fill="x", padx=20, pady=5)
        
        # Mention role
        self.mention_role = SettingEntry(
            section,
            "Mention Role ID:",
            settings.get("mention_role_id", ""),
            placeholder="Leave empty to disable"
        )
        self.mention_role.pack(fill="x", padx=20, pady=5)
        
        # Rate limit
        rate_frame = ctk.CTkFrame(section, fg_color="transparent")
        rate_frame.pack(fill="x", padx=20, pady=(5, 15))
        
        ctk.CTkLabel(
            rate_frame,
            text="Rate Limit (seconds):",
            font=ctk.CTkFont(size=13),
            text_color=THEME["text_secondary"],
            width=150,
            anchor="w"
        ).pack(side="left")
        
        self.rate_limit = ctk.CTkEntry(
            rate_frame,
            width=80,
            height=36,
            fg_color=THEME["bg_dark"],
            border_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=13)
        )
        self.rate_limit.pack(side="left", padx=10)
        self.rate_limit.insert(0, str(settings.get("rate_limit_seconds", 1)))
    
    def _create_help_section(self, parent):
        """Help section"""
        section = ctk.CTkFrame(parent, fg_color=THEME["bg_medium"], corner_radius=12)
        section.pack(fill="x", pady=8)
        
        SectionHeader(section, "❓ How to Setup").pack(fill="x", padx=20, pady=(15, 10))
        
        help_text = """1️⃣  Go to your Discord Server Settings → Integrations → Webhooks

2️⃣  Click "New Webhook" and give it a name (e.g., "SCUM Kill Feed")

3️⃣  Choose the channel where notifications should be posted

4️⃣  Click "Copy Webhook URL" and paste it in the corresponding field above

5️⃣  Click "Test" to verify the webhook is working

6️⃣  Repeat for each feed type you want to enable

💡 Tip: You can use the same webhook URL for multiple feeds, 
      or create separate webhooks for each feed type."""
        
        ctk.CTkLabel(
            section,
            text=help_text,
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_secondary"],
            justify="left"
        ).pack(fill="x", padx=20, pady=(0, 15))
    
    def set_discord_bot(self, bot: DiscordBot):
        """Set Discord bot instance"""
        self.discord_bot = bot
        if bot:
            bot.add_status_callback(self._on_bot_status)
    
    def set_server_process(self, server_process):
        """Set server process for status monitoring"""
        self.server_process = server_process
        if server_process:
            server_process.add_status_callback(self._on_server_status)
    
    def _on_server_status(self, status: str, data: dict):
        """Handle server status updates"""
        if status == "running":
            self.server_status_dot.configure(text_color=THEME["success"])
            uptime = data.get("uptime", "")
            self.server_status_label.configure(
                text=f"Online",
                text_color=THEME["success"]
            )
        elif status == "stopped":
            self.server_status_dot.configure(text_color=THEME["accent_error"])
            self.server_status_label.configure(
                text="Offline",
                text_color=THEME["accent_error"]
            )
            # Reset player count
            self.update_player_count(0, 64)
        elif status == "error":
            self.server_status_dot.configure(text_color=THEME["accent_warning"])
            self.server_status_label.configure(
                text="Error",
                text_color=THEME["accent_warning"]
            )
    
    def update_player_count(self, current: int, max_players: int):
        """Update player count display"""
        if hasattr(self, 'players_count_label'):
            # Update count with color based on population
            if current == 0:
                color = THEME["text_muted"]
            elif current < max_players * 0.5:
                color = THEME["accent_primary"]  # Green - Low
            elif current < max_players * 0.8:
                color = THEME["accent_warning"]  # Yellow - Medium
            else:
                color = THEME["accent_error"]  # Red - High/Full
            
            self.players_count_label.configure(text=str(current), text_color=color)
            self.players_max_label.configure(text=f"/ {max_players}")
    
    def _on_bot_status(self, status: str, message: str):
        """Handle bot status updates"""
        colors = {
            "running": THEME["success"],
            "stopped": THEME["text_muted"],
            "disabled": THEME["text_muted"],
            "error": THEME["accent_error"],
        }
        
        color = colors.get(status, THEME["text_muted"])
        
        # Update header status
        self.status_dot.configure(text_color=color)
        self.status_text.configure(text=message)
        
        # Update general section status
        if hasattr(self, 'bot_status_dot'):
            self.bot_status_dot.configure(text_color=color)
            self.bot_status_label.configure(text=message, text_color=color)
    
    def _test_webhook(self, url: str, feed_type: str) -> bool:
        """Test a webhook URL"""
        if self.discord_bot:
            return self.discord_bot.test_webhook(url, feed_type)
        
        # Fallback test without bot
        from discord_bot import DiscordWebhook
        webhook = DiscordWebhook(url)
        embed = {
            "title": "🧪 Test Message",
            "description": "This is a test from SCUM Server Manager",
            "color": 0x00FF88,
            "footer": {"text": "If you see this, the webhook is working!"}
        }
        return webhook.send(embed=embed)
    
    def _save_settings(self):
        """Save all Discord settings"""
        try:
            settings = {
                "enabled": self.enable_discord.get(),
                "server_name": self.server_name.get(),
                
                # Webhooks
                "kill_webhook": self.webhooks["kill"].get(),
                "chat_webhook": self.webhooks["chat"].get(),
                "admin_webhook": self.webhooks["admin"].get(),
                "gameplay_webhook": self.webhooks["gameplay"].get(),
                "server_webhook": self.webhooks["server"].get(),
                
                # Feed toggles
                "kill_enabled": self.feed_toggles["kill"].get(),
                "chat_enabled": self.feed_toggles["chat"].get(),
                "admin_enabled": self.feed_toggles["admin"].get(),
                "gameplay_enabled": self.feed_toggles["gameplay"].get(),
                "server_enabled": self.feed_toggles["server"].get(),
                
                # Options
                "use_embeds": self.use_embeds.get(),
                "include_timestamp": self.include_timestamp.get(),
                "mention_role_id": self.mention_role.get(),
                "rate_limit_seconds": int(self.rate_limit.get() or 1),
            }
            
            self.config.set("discord_settings", settings)
            
            # Reload bot settings
            if self.discord_bot:
                self.discord_bot.save_settings(settings)
                
                # Restart bot if enabled
                self.discord_bot.stop()
                if settings["enabled"]:
                    self.discord_bot.start()
            
            messagebox.showinfo("Success", "Discord settings saved successfully!")
            
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid value: {str(e)}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {str(e)}")
