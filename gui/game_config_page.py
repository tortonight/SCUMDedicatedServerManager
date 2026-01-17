"""
Game Configuration Page for SCUM Server Manager
Advanced game settings configuration
"""
import customtkinter as ctk
from pathlib import Path
from tkinter import messagebox
import json

from config import THEME, AppConfig
from gui.components import (
    GlowButton, OutlineButton, SectionHeader,
    SettingEntry, SettingSwitch
)


class SliderSetting(ctk.CTkFrame):
    """Setting with slider control"""
    
    def __init__(self, master, label: str, min_val: float = 0, max_val: float = 100,
                 default: float = 50, step: float = 1, suffix: str = "", **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.min_val = min_val
        self.max_val = max_val
        self.step = step
        self.suffix = suffix
        
        self.grid_columnconfigure(1, weight=1)
        
        # Label
        self.label = ctk.CTkLabel(
            self,
            text=label,
            font=ctk.CTkFont(size=13),
            text_color=THEME["text_secondary"],
            width=180,
            anchor="w"
        )
        self.label.grid(row=0, column=0, sticky="w", padx=(0, 10))
        
        # Slider
        self.slider = ctk.CTkSlider(
            self,
            from_=min_val,
            to=max_val,
            number_of_steps=int((max_val - min_val) / step) if step else None,
            fg_color=THEME["bg_dark"],
            progress_color=THEME["accent_primary"],
            button_color=THEME["text_primary"],
            button_hover_color=THEME["accent_primary"],
            command=self._on_slider_change
        )
        self.slider.grid(row=0, column=1, sticky="ew", padx=10)
        self.slider.set(default)
        
        # Value label
        self.value_label = ctk.CTkLabel(
            self,
            text=f"{default}{suffix}",
            font=ctk.CTkFont(family="Consolas", size=13),
            text_color=THEME["accent_primary"],
            width=80
        )
        self.value_label.grid(row=0, column=2, sticky="e")
    
    def _on_slider_change(self, value):
        """Handle slider value change"""
        # Round to step
        if self.step >= 1:
            value = round(value)
        else:
            value = round(value, 2)
        self.value_label.configure(text=f"{value}{self.suffix}")
    
    def get(self) -> float:
        """Get current value"""
        value = self.slider.get()
        if self.step >= 1:
            return round(value)
        return round(value, 2)
    
    def set(self, value: float):
        """Set slider value"""
        self.slider.set(value)
        self._on_slider_change(value)


class DropdownSetting(ctk.CTkFrame):
    """Setting with dropdown selection"""
    
    def __init__(self, master, label: str, options: list, default: str = None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.grid_columnconfigure(1, weight=1)
        
        # Label
        self.label = ctk.CTkLabel(
            self,
            text=label,
            font=ctk.CTkFont(size=13),
            text_color=THEME["text_secondary"],
            width=180,
            anchor="w"
        )
        self.label.grid(row=0, column=0, sticky="w", padx=(0, 10))
        
        # Dropdown
        self.dropdown = ctk.CTkOptionMenu(
            self,
            values=options,
            fg_color=THEME["bg_dark"],
            button_color=THEME["bg_light"],
            button_hover_color=THEME["border_color"],
            dropdown_fg_color=THEME["bg_medium"],
            dropdown_hover_color=THEME["bg_light"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=13),
            width=200
        )
        self.dropdown.grid(row=0, column=1, sticky="w", padx=10)
        if default:
            self.dropdown.set(default)
    
    def get(self) -> str:
        """Get selected value"""
        return self.dropdown.get()
    
    def set(self, value: str):
        """Set dropdown value"""
        self.dropdown.set(value)


class TextEntrySetting(ctk.CTkFrame):
    """Setting with text entry"""
    
    def __init__(self, master, label: str, default: str = "", placeholder: str = "", 
                 show: str = None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.grid_columnconfigure(1, weight=1)
        
        # Label
        self.label = ctk.CTkLabel(
            self,
            text=label,
            font=ctk.CTkFont(size=13),
            text_color=THEME["text_secondary"],
            width=180,
            anchor="w"
        )
        self.label.grid(row=0, column=0, sticky="w", padx=(0, 10))
        
        # Entry
        self.entry = ctk.CTkEntry(
            self,
            fg_color=THEME["bg_dark"],
            border_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            placeholder_text=placeholder,
            font=ctk.CTkFont(size=13),
            height=32
        )
        if show:
            self.entry.configure(show=show)
        self.entry.grid(row=0, column=1, sticky="ew", padx=10)
        if default:
            self.entry.insert(0, default)
    
    def get(self) -> str:
        """Get entry value"""
        return self.entry.get()
    
    def set(self, value: str):
        """Set entry value"""
        self.entry.delete(0, "end")
        if value:
            self.entry.insert(0, value)


class GameConfigPage(ctk.CTkFrame):
    """Game configuration page with all SCUM server settings"""
    
    def __init__(self, master, app_config: AppConfig, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.config = app_config
        self.game_settings = self._load_game_settings()
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        self._create_header()
        self._create_settings()
    
    def _get_config_path(self) -> str:
        """Get the config file path"""
        # Check if we have a saved config path
        saved_path = self.config.get("game_config_path", "")
        if saved_path:
            return saved_path
        
        server_path = Path(self.config.get("server_path", "F:\\Server\\SCUM"))
        config_path = server_path / "SCUM" / "Saved" / "Config" / "WindowsServer" / "ServerSettings.ini"
        return str(config_path)
    
    def _browse_config_path(self):
        """Browse for ServerSettings.ini file"""
        from tkinter import filedialog
        
        current_path = self.config_path_entry.get()
        initial_dir = Path(current_path).parent if current_path else Path("F:\\Server\\SCUM")
        
        file_path = filedialog.askopenfilename(
            title="Select ServerSettings.ini",
            initialdir=initial_dir,
            filetypes=[("INI files", "*.ini"), ("All files", "*.*")]
        )
        
        if file_path:
            self.config_path_entry.delete(0, "end")
            self.config_path_entry.insert(0, file_path)
            self.config.set("game_config_path", file_path)
            
            # Auto-load the file
            try:
                self._parse_ini_file(Path(file_path))
                messagebox.showinfo("Success", f"Settings loaded from:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load settings: {str(e)}")
    
    def _load_game_settings(self) -> dict:
        """Load game settings from config"""
        return self.config.get("game_settings", self._get_default_game_settings())
    
    def _get_default_game_settings(self) -> dict:
        """Get default game settings"""
        return {
            # Server Info
            "server_name": "SCUM Server",
            "server_description": "Server Description",
            "server_password": "",
            "server_playstyle": "PVP",
            "max_players": 64,
            "welcome_message": "Welcome to our SCUM Server",
            "message_of_the_day": "This is the Message of the Day.",
            "admin_steam_ids": [],
            
            # Time & Weather
            "time_day_length": 60,  # minutes
            "time_night_length": 30,  # minutes
            "weather_frequency": 50,  # %
            "starting_time": "12:00",
            
            # Gameplay
            "loot_respawn_time": 1800,  # seconds
            "loot_multiplier": 1.0,
            "vehicle_spawn_rate": 1.0,
            "fame_points_multiplier": 1.0,
            
            # PvP Settings
            "friendly_fire": False,
            "kill_feed": True,
            "show_name_tags": True,
            "name_tag_distance": 50,  # meters
            
            # Survival
            "metabolism_speed": 1.0,
            "stamina_drain": 1.0,
            "health_regen": 1.0,
            "hunger_rate": 1.0,
            "thirst_rate": 1.0,
            
            # Puppets (Zombies)
            "puppet_spawn_rate": 1.0,
            "puppet_damage": 1.0,
            "puppet_health": 1.0,
            "puppet_awareness": 1.0,
            "horde_enabled": True,
            "horde_size": 50,
            
            # Animals
            "animal_spawn_rate": 1.0,
            "animal_damage": 1.0,
            
            # Building
            "building_enabled": True,
            "building_decay_time": 168,  # hours
            "max_buildings_per_player": 3,
            "building_damage_multiplier": 1.0,
            
            # Squads
            "max_squad_size": 8,
            "squad_friendly_fire": False,
            
            # Events
            "cargo_drop_enabled": True,
            "cargo_drop_interval": 3600,  # seconds
            "trader_enabled": True,
            
            # Respawn
            "respawn_time": 30,  # seconds
            "respawn_type": "Random",  # Random, Shelter, Squad
            "keep_items_on_death": False,
        }
    
    def _create_header(self):
        """Create page header"""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=30, pady=(30, 10))
        
        ctk.CTkLabel(
            header,
            text="🎮  Game Configuration",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=THEME["text_primary"]
        ).pack(side="left")
        
        # Buttons
        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.pack(side="right")
        
        OutlineButton(
            btn_frame,
            text="📂  Load INI",
            command=self._load_ini_file,
            width=100,
            color="secondary"
        ).pack(side="left", padx=5)
        
        OutlineButton(
            btn_frame,
            text="↺  Reset",
            command=self._reset_defaults,
            width=80,
            color="warning"
        ).pack(side="left", padx=5)
        
        GlowButton(
            btn_frame,
            text="💾  Save Settings",
            command=self._save_settings,
            color="primary",
            width=140
        ).pack(side="left", padx=5)
        
        # Config path selector
        path_frame = ctk.CTkFrame(self, fg_color=THEME["bg_medium"], corner_radius=8)
        path_frame.grid(row=1, column=0, sticky="ew", padx=30, pady=(0, 10))
        path_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            path_frame,
            text="📁 Config Path:",
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_secondary"]
        ).grid(row=0, column=0, padx=(15, 5), pady=8, sticky="w")
        
        self.config_path_entry = ctk.CTkEntry(
            path_frame,
            font=ctk.CTkFont(family="Consolas", size=11),
            fg_color=THEME["bg_dark"],
            border_color=THEME["border_color"],
            text_color=THEME["accent_primary"],
            height=32
        )
        self.config_path_entry.grid(row=0, column=1, padx=5, pady=8, sticky="ew")
        self.config_path_entry.insert(0, self._get_config_path())
        
        ctk.CTkButton(
            path_frame,
            text="Browse",
            command=self._browse_config_path,
            fg_color=THEME["bg_light"],
            hover_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=12),
            width=80,
            height=32
        ).grid(row=0, column=2, padx=(5, 15), pady=8)
    
    def _create_settings(self):
        """Create settings form"""
        # Scrollable container
        scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_fg_color=THEME["bg_medium"],
            scrollbar_button_color=THEME["border_color"]
        )
        scroll.grid(row=2, column=0, sticky="nsew", padx=30, pady=10)
        scroll.grid_columnconfigure(0, weight=1)
        
        # Store all setting widgets
        self.setting_widgets = {}
        
        # === SERVER INFO ===
        self._create_server_info_section(scroll)
        
        # === TIME & WEATHER ===
        self._create_time_weather_section(scroll)
        
        # === GAMEPLAY ===
        self._create_gameplay_section(scroll)
        
        # === PVP SETTINGS ===
        self._create_pvp_section(scroll)
        
        # === SURVIVAL ===
        self._create_survival_section(scroll)
        
        # === PUPPETS (ZOMBIES) ===
        self._create_puppets_section(scroll)
        
        # === ANIMALS ===
        self._create_animals_section(scroll)
        
        # === BUILDING ===
        self._create_building_section(scroll)
        
        # === SQUADS ===
        self._create_squads_section(scroll)
        
        # === EVENTS ===
        self._create_events_section(scroll)
        
        # === RESPAWN ===
        self._create_respawn_section(scroll)
        
        # === ADMIN USERS ===
        self._create_admin_users_section(scroll)
    
    def _create_section(self, parent, title: str, icon: str = "⚙️") -> ctk.CTkFrame:
        """Create a settings section"""
        section = ctk.CTkFrame(parent, fg_color=THEME["bg_medium"], corner_radius=12)
        section.pack(fill="x", pady=8)
        
        SectionHeader(section, f"{icon} {title}").pack(fill="x", padx=20, pady=(15, 10))
        
        return section
    
    def _create_server_info_section(self, parent):
        """Server Info settings"""
        section = self._create_section(parent, "Server Info", "🖥️")
        
        self.setting_widgets["server_name"] = TextEntrySetting(
            section, "Server Name:",
            self.game_settings.get("server_name", "SCUM Server"),
            placeholder="Enter server name"
        )
        self.setting_widgets["server_name"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["server_description"] = TextEntrySetting(
            section, "Description:",
            self.game_settings.get("server_description", "Server Description"),
            placeholder="Enter server description"
        )
        self.setting_widgets["server_description"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["server_password"] = TextEntrySetting(
            section, "Password:",
            self.game_settings.get("server_password", ""),
            placeholder="Leave empty for no password",
            show="*"
        )
        self.setting_widgets["server_password"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["server_playstyle"] = DropdownSetting(
            section, "Playstyle:",
            ["PVP", "PVE"],
            self.game_settings.get("server_playstyle", "PVP")
        )
        self.setting_widgets["server_playstyle"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["max_players"] = SliderSetting(
            section, "Max Players:", 1, 100,
            self.game_settings.get("max_players", 64), 1, ""
        )
        self.setting_widgets["max_players"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["welcome_message"] = TextEntrySetting(
            section, "Welcome Message:",
            self.game_settings.get("welcome_message", "Welcome to our SCUM Server"),
            placeholder="Message shown when players join"
        )
        self.setting_widgets["welcome_message"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["message_of_the_day"] = TextEntrySetting(
            section, "Message of the Day:",
            self.game_settings.get("message_of_the_day", "This is the Message of the Day."),
            placeholder="Daily message"
        )
        self.setting_widgets["message_of_the_day"].pack(fill="x", padx=20, pady=(5, 15))
    
    def _create_time_weather_section(self, parent):
        """Time & Weather settings"""
        section = self._create_section(parent, "Time & Weather", "🌤️")
        
        self.setting_widgets["time_day_length"] = SliderSetting(
            section, "Day Length:", 10, 180, 
            self.game_settings.get("time_day_length", 60), 5, " min"
        )
        self.setting_widgets["time_day_length"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["time_night_length"] = SliderSetting(
            section, "Night Length:", 10, 180,
            self.game_settings.get("time_night_length", 30), 5, " min"
        )
        self.setting_widgets["time_night_length"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["weather_frequency"] = SliderSetting(
            section, "Weather Frequency:", 0, 100,
            self.game_settings.get("weather_frequency", 50), 5, "%"
        )
        self.setting_widgets["weather_frequency"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["starting_time"] = DropdownSetting(
            section, "Starting Time:",
            ["00:00", "06:00", "12:00", "18:00", "Random"],
            self.game_settings.get("starting_time", "12:00")
        )
        self.setting_widgets["starting_time"].pack(fill="x", padx=20, pady=(5, 15))
    
    def _create_gameplay_section(self, parent):
        """Gameplay settings"""
        section = self._create_section(parent, "Gameplay", "🎯")
        
        self.setting_widgets["loot_multiplier"] = SliderSetting(
            section, "Loot Multiplier:", 0.1, 5.0,
            self.game_settings.get("loot_multiplier", 1.0), 0.1, "x"
        )
        self.setting_widgets["loot_multiplier"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["loot_respawn_time"] = SliderSetting(
            section, "Loot Respawn Time:", 300, 7200,
            self.game_settings.get("loot_respawn_time", 1800), 60, " sec"
        )
        self.setting_widgets["loot_respawn_time"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["vehicle_spawn_rate"] = SliderSetting(
            section, "Vehicle Spawn Rate:", 0.1, 3.0,
            self.game_settings.get("vehicle_spawn_rate", 1.0), 0.1, "x"
        )
        self.setting_widgets["vehicle_spawn_rate"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["fame_points_multiplier"] = SliderSetting(
            section, "Fame Points Multiplier:", 0.1, 10.0,
            self.game_settings.get("fame_points_multiplier", 1.0), 0.1, "x"
        )
        self.setting_widgets["fame_points_multiplier"].pack(fill="x", padx=20, pady=(5, 15))
    
    def _create_pvp_section(self, parent):
        """PvP settings"""
        section = self._create_section(parent, "PvP Settings", "⚔️")
        
        self.setting_widgets["friendly_fire"] = SettingSwitch(
            section, "Friendly Fire:",
            self.game_settings.get("friendly_fire", False)
        )
        self.setting_widgets["friendly_fire"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["kill_feed"] = SettingSwitch(
            section, "Show Kill Feed:",
            self.game_settings.get("kill_feed", True)
        )
        self.setting_widgets["kill_feed"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["show_name_tags"] = SettingSwitch(
            section, "Show Name Tags:",
            self.game_settings.get("show_name_tags", True)
        )
        self.setting_widgets["show_name_tags"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["name_tag_distance"] = SliderSetting(
            section, "Name Tag Distance:", 0, 200,
            self.game_settings.get("name_tag_distance", 50), 5, "m"
        )
        self.setting_widgets["name_tag_distance"].pack(fill="x", padx=20, pady=(5, 15))
    
    def _create_survival_section(self, parent):
        """Survival settings"""
        section = self._create_section(parent, "Survival / Metabolism", "❤️")
        
        self.setting_widgets["metabolism_speed"] = SliderSetting(
            section, "Metabolism Speed:", 0.1, 5.0,
            self.game_settings.get("metabolism_speed", 1.0), 0.1, "x"
        )
        self.setting_widgets["metabolism_speed"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["stamina_drain"] = SliderSetting(
            section, "Stamina Drain:", 0.1, 5.0,
            self.game_settings.get("stamina_drain", 1.0), 0.1, "x"
        )
        self.setting_widgets["stamina_drain"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["health_regen"] = SliderSetting(
            section, "Health Regeneration:", 0.1, 5.0,
            self.game_settings.get("health_regen", 1.0), 0.1, "x"
        )
        self.setting_widgets["health_regen"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["hunger_rate"] = SliderSetting(
            section, "Hunger Rate:", 0.1, 5.0,
            self.game_settings.get("hunger_rate", 1.0), 0.1, "x"
        )
        self.setting_widgets["hunger_rate"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["thirst_rate"] = SliderSetting(
            section, "Thirst Rate:", 0.1, 5.0,
            self.game_settings.get("thirst_rate", 1.0), 0.1, "x"
        )
        self.setting_widgets["thirst_rate"].pack(fill="x", padx=20, pady=(5, 15))
    
    def _create_puppets_section(self, parent):
        """Puppets (Zombies) settings"""
        section = self._create_section(parent, "Puppets (Zombies)", "🧟")
        
        self.setting_widgets["puppet_spawn_rate"] = SliderSetting(
            section, "Spawn Rate:", 0, 5.0,
            self.game_settings.get("puppet_spawn_rate", 1.0), 0.1, "x"
        )
        self.setting_widgets["puppet_spawn_rate"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["puppet_damage"] = SliderSetting(
            section, "Damage:", 0.1, 5.0,
            self.game_settings.get("puppet_damage", 1.0), 0.1, "x"
        )
        self.setting_widgets["puppet_damage"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["puppet_health"] = SliderSetting(
            section, "Health:", 0.1, 5.0,
            self.game_settings.get("puppet_health", 1.0), 0.1, "x"
        )
        self.setting_widgets["puppet_health"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["puppet_awareness"] = SliderSetting(
            section, "Awareness:", 0.1, 5.0,
            self.game_settings.get("puppet_awareness", 1.0), 0.1, "x"
        )
        self.setting_widgets["puppet_awareness"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["horde_enabled"] = SettingSwitch(
            section, "Enable Hordes:",
            self.game_settings.get("horde_enabled", True)
        )
        self.setting_widgets["horde_enabled"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["horde_size"] = SliderSetting(
            section, "Max Horde Size:", 10, 200,
            self.game_settings.get("horde_size", 50), 5, ""
        )
        self.setting_widgets["horde_size"].pack(fill="x", padx=20, pady=(5, 15))
    
    def _create_animals_section(self, parent):
        """Animal settings"""
        section = self._create_section(parent, "Animals", "🐻")
        
        self.setting_widgets["animal_spawn_rate"] = SliderSetting(
            section, "Spawn Rate:", 0, 5.0,
            self.game_settings.get("animal_spawn_rate", 1.0), 0.1, "x"
        )
        self.setting_widgets["animal_spawn_rate"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["animal_damage"] = SliderSetting(
            section, "Damage:", 0.1, 5.0,
            self.game_settings.get("animal_damage", 1.0), 0.1, "x"
        )
        self.setting_widgets["animal_damage"].pack(fill="x", padx=20, pady=(5, 15))
    
    def _create_building_section(self, parent):
        """Building settings"""
        section = self._create_section(parent, "Base Building", "🏠")
        
        self.setting_widgets["building_enabled"] = SettingSwitch(
            section, "Enable Building:",
            self.game_settings.get("building_enabled", True)
        )
        self.setting_widgets["building_enabled"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["max_buildings_per_player"] = SliderSetting(
            section, "Max Bases Per Player:", 1, 10,
            self.game_settings.get("max_buildings_per_player", 3), 1, ""
        )
        self.setting_widgets["max_buildings_per_player"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["building_decay_time"] = SliderSetting(
            section, "Decay Time:", 24, 720,
            self.game_settings.get("building_decay_time", 168), 12, " hrs"
        )
        self.setting_widgets["building_decay_time"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["building_damage_multiplier"] = SliderSetting(
            section, "Damage Multiplier:", 0.1, 5.0,
            self.game_settings.get("building_damage_multiplier", 1.0), 0.1, "x"
        )
        self.setting_widgets["building_damage_multiplier"].pack(fill="x", padx=20, pady=(5, 15))
    
    def _create_squads_section(self, parent):
        """Squad settings"""
        section = self._create_section(parent, "Squads", "👥")
        
        self.setting_widgets["max_squad_size"] = SliderSetting(
            section, "Max Squad Size:", 2, 20,
            self.game_settings.get("max_squad_size", 8), 1, ""
        )
        self.setting_widgets["max_squad_size"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["squad_friendly_fire"] = SettingSwitch(
            section, "Squad Friendly Fire:",
            self.game_settings.get("squad_friendly_fire", False)
        )
        self.setting_widgets["squad_friendly_fire"].pack(fill="x", padx=20, pady=(5, 15))
    
    def _create_events_section(self, parent):
        """Events settings"""
        section = self._create_section(parent, "Events", "📦")
        
        self.setting_widgets["cargo_drop_enabled"] = SettingSwitch(
            section, "Enable Cargo Drops:",
            self.game_settings.get("cargo_drop_enabled", True)
        )
        self.setting_widgets["cargo_drop_enabled"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["cargo_drop_interval"] = SliderSetting(
            section, "Cargo Drop Interval:", 600, 14400,
            self.game_settings.get("cargo_drop_interval", 3600), 300, " sec"
        )
        self.setting_widgets["cargo_drop_interval"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["trader_enabled"] = SettingSwitch(
            section, "Enable Traders:",
            self.game_settings.get("trader_enabled", True)
        )
        self.setting_widgets["trader_enabled"].pack(fill="x", padx=20, pady=(5, 15))
    
    def _create_respawn_section(self, parent):
        """Respawn settings"""
        section = self._create_section(parent, "Respawn", "💀")
        
        self.setting_widgets["respawn_time"] = SliderSetting(
            section, "Respawn Time:", 0, 300,
            self.game_settings.get("respawn_time", 30), 5, " sec"
        )
        self.setting_widgets["respawn_time"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["respawn_type"] = DropdownSetting(
            section, "Respawn Type:",
            ["Random", "Sector", "Shelter", "Squad", "Squad + Shelter"],
            self.game_settings.get("respawn_type", "Random")
        )
        self.setting_widgets["respawn_type"].pack(fill="x", padx=20, pady=5)
        
        self.setting_widgets["keep_items_on_death"] = SettingSwitch(
            section, "Keep Items On Death:",
            self.game_settings.get("keep_items_on_death", False)
        )
        self.setting_widgets["keep_items_on_death"].pack(fill="x", padx=20, pady=(5, 15))
    
    def _create_admin_users_section(self, parent):
        """Admin Users settings"""
        section = self._create_section(parent, "Admin Users", "👑")
        
        # === ServerSettingsAdminUsers.ini ===
        ctk.CTkLabel(
            section,
            text="📄 ServerSettingsAdminUsers.ini - Simple Admin List (SteamID only)",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=THEME["accent_primary"]
        ).pack(anchor="w", padx=20, pady=(0, 5))
        
        # Path selector for simple admins
        simple_path_frame = ctk.CTkFrame(section, fg_color="transparent")
        simple_path_frame.pack(fill="x", padx=20, pady=(0, 5))
        simple_path_frame.grid_columnconfigure(0, weight=1)
        
        self.simple_admin_path_entry = ctk.CTkEntry(
            simple_path_frame,
            font=ctk.CTkFont(family="Consolas", size=10),
            fg_color=THEME["bg_dark"],
            border_color=THEME["border_color"],
            text_color=THEME["text_muted"],
            height=28
        )
        self.simple_admin_path_entry.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.simple_admin_path_entry.insert(0, self._get_simple_admin_path())
        
        ctk.CTkButton(
            simple_path_frame,
            text="Browse",
            command=self._browse_simple_admin_path,
            fg_color=THEME["bg_light"],
            hover_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=11),
            width=70,
            height=28
        ).grid(row=0, column=1)
        
        # Simple admin list frame
        simple_frame = ctk.CTkFrame(section, fg_color=THEME["bg_dark"], corner_radius=8)
        simple_frame.pack(fill="x", padx=20, pady=5)
        
        self.simple_admin_listbox = ctk.CTkTextbox(
            simple_frame,
            height=80,
            fg_color=THEME["bg_dark"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(family="Consolas", size=12),
            border_width=0
        )
        self.simple_admin_listbox.pack(fill="x", padx=5, pady=5)
        
        # Add simple admin frame
        simple_add_frame = ctk.CTkFrame(section, fg_color="transparent")
        simple_add_frame.pack(fill="x", padx=20, pady=5)
        simple_add_frame.grid_columnconfigure(0, weight=1)
        
        self.simple_admin_entry = ctk.CTkEntry(
            simple_add_frame,
            placeholder_text="SteamID (e.g. 76561198196638689)",
            fg_color=THEME["bg_dark"],
            border_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=12),
            height=32
        )
        self.simple_admin_entry.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        
        ctk.CTkButton(
            simple_add_frame,
            text="➕ Add",
            command=self._add_simple_admin,
            fg_color=THEME["accent_primary"],
            hover_color="#00cc6a",
            text_color=THEME["bg_dark"],
            font=ctk.CTkFont(size=12, weight="bold"),
            width=70,
            height=32
        ).grid(row=0, column=1, padx=2)
        
        ctk.CTkButton(
            simple_add_frame,
            text="➖ Remove",
            command=self._remove_simple_admin,
            fg_color=THEME["accent_error"],
            hover_color="#cc2952",
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=12, weight="bold"),
            width=80,
            height=32
        ).grid(row=0, column=2, padx=2)
        
        ctk.CTkButton(
            simple_add_frame,
            text="💾 Save",
            command=self._save_simple_admins,
            fg_color=THEME["bg_light"],
            hover_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=12, weight="bold"),
            width=70,
            height=32
        ).grid(row=0, column=3, padx=2)
        
        # Separator
        ctk.CTkFrame(section, height=2, fg_color=THEME["border_color"]).pack(fill="x", padx=20, pady=15)
        
        # === AdminUsers.ini ===
        ctk.CTkLabel(
            section,
            text="📄 AdminUsers.ini - Advanced Admin List (with Permissions)",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=THEME["accent_primary"]
        ).pack(anchor="w", padx=20, pady=(0, 5))
        
        # Path selector for advanced admins
        admin_path_frame = ctk.CTkFrame(section, fg_color="transparent")
        admin_path_frame.pack(fill="x", padx=20, pady=(0, 5))
        admin_path_frame.grid_columnconfigure(0, weight=1)
        
        self.admin_path_entry = ctk.CTkEntry(
            admin_path_frame,
            font=ctk.CTkFont(family="Consolas", size=10),
            fg_color=THEME["bg_dark"],
            border_color=THEME["border_color"],
            text_color=THEME["text_muted"],
            height=28
        )
        self.admin_path_entry.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.admin_path_entry.insert(0, self._get_admin_users_path_str())
        
        ctk.CTkButton(
            admin_path_frame,
            text="Browse",
            command=self._browse_admin_path,
            fg_color=THEME["bg_light"],
            hover_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=11),
            width=70,
            height=28
        ).grid(row=0, column=1)
        
        ctk.CTkLabel(
            section,
            text="Format: SteamID[Permission1,Permission2,...]",
            font=ctk.CTkFont(size=11),
            text_color=THEME["text_muted"]
        ).pack(anchor="w", padx=20, pady=(0, 5))
        
        # Admin list frame
        list_frame = ctk.CTkFrame(section, fg_color=THEME["bg_dark"], corner_radius=8)
        list_frame.pack(fill="x", padx=20, pady=5)
        
        # Scrollable list
        self.admin_listbox = ctk.CTkTextbox(
            list_frame,
            height=120,
            fg_color=THEME["bg_dark"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(family="Consolas", size=12),
            border_width=0
        )
        self.admin_listbox.pack(fill="x", padx=5, pady=5)
        
        # Load existing admins
        self._load_simple_admins()
        self._load_admin_users()
        
        # Add new admin frame
        add_frame = ctk.CTkFrame(section, fg_color="transparent")
        add_frame.pack(fill="x", padx=20, pady=5)
        add_frame.grid_columnconfigure(0, weight=1)
        
        self.new_admin_entry = ctk.CTkEntry(
            add_frame,
            placeholder_text="SteamID (e.g. 76561198196638689)",
            fg_color=THEME["bg_dark"],
            border_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=12),
            height=32
        )
        self.new_admin_entry.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        
        # Permissions dropdown
        self.permissions_var = ctk.StringVar(value="All Permissions")
        self.permissions_menu = ctk.CTkOptionMenu(
            add_frame,
            values=[
                "All Permissions",
                "SetGodMode,RestartServer",
                "SetGodMode",
                "RestartServer",
                "Teleport",
                "SpawnItem",
                "Custom..."
            ],
            variable=self.permissions_var,
            fg_color=THEME["bg_dark"],
            button_color=THEME["bg_light"],
            dropdown_fg_color=THEME["bg_medium"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=11),
            width=160,
            height=32
        )
        self.permissions_menu.grid(row=0, column=1, padx=5)
        
        # Buttons
        btn_frame = ctk.CTkFrame(section, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(5, 15))
        
        ctk.CTkButton(
            btn_frame,
            text="➕ Add Admin",
            command=self._add_admin,
            fg_color=THEME["accent_primary"],
            hover_color="#00cc6a",
            text_color=THEME["bg_dark"],
            font=ctk.CTkFont(size=12, weight="bold"),
            width=100,
            height=32
        ).pack(side="left", padx=(0, 5))
        
        ctk.CTkButton(
            btn_frame,
            text="➖ Remove Selected",
            command=self._remove_admin,
            fg_color=THEME["accent_error"],
            hover_color="#cc2952",
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=12, weight="bold"),
            width=130,
            height=32
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="💾 Save Admins",
            command=self._save_admin_users,
            fg_color=THEME["bg_light"],
            hover_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            font=ctk.CTkFont(size=12, weight="bold"),
            width=110,
            height=32
        ).pack(side="left", padx=5)
    
    def _get_simple_admin_path(self) -> str:
        """Get ServerSettingsAdminUsers.ini path"""
        config_path = Path(self.config_path_entry.get())
        return str(config_path.parent / "ServerSettingsAdminUsers.ini")
    
    def _get_admin_users_path_str(self) -> str:
        """Get AdminUsers.ini path as string"""
        config_path = Path(self.config_path_entry.get())
        return str(config_path.parent / "AdminUsers.ini")
    
    def _browse_simple_admin_path(self):
        """Browse for ServerSettingsAdminUsers.ini"""
        from tkinter import filedialog
        
        current_path = self.simple_admin_path_entry.get()
        initial_dir = Path(current_path).parent if current_path else Path("F:\\Server\\SCUM")
        
        file_path = filedialog.askopenfilename(
            title="Select ServerSettingsAdminUsers.ini",
            initialdir=initial_dir,
            filetypes=[("INI files", "*.ini"), ("All files", "*.*")]
        )
        
        if file_path:
            self.simple_admin_path_entry.delete(0, "end")
            self.simple_admin_path_entry.insert(0, file_path)
            self._load_simple_admins_from_file()
    
    def _browse_admin_path(self):
        """Browse for AdminUsers.ini"""
        from tkinter import filedialog
        
        current_path = self.admin_path_entry.get()
        initial_dir = Path(current_path).parent if current_path else Path("F:\\Server\\SCUM")
        
        file_path = filedialog.askopenfilename(
            title="Select AdminUsers.ini",
            initialdir=initial_dir,
            filetypes=[("INI files", "*.ini"), ("All files", "*.*")]
        )
        
        if file_path:
            self.admin_path_entry.delete(0, "end")
            self.admin_path_entry.insert(0, file_path)
            self._load_admin_users_from_file()
    
    def _add_simple_admin(self):
        """Add simple admin to list"""
        steam_id = self.simple_admin_entry.get().strip()
        if not steam_id:
            messagebox.showwarning("Warning", "Please enter a Steam ID")
            return
        
        # Add to listbox
        current = self.simple_admin_listbox.get("1.0", "end").strip()
        if current:
            self.simple_admin_listbox.insert("end", f"\n{steam_id}")
        else:
            self.simple_admin_listbox.insert("1.0", steam_id)
        
        # Clear entry
        self.simple_admin_entry.delete(0, "end")
    
    def _remove_simple_admin(self):
        """Remove selected simple admin"""
        try:
            current_pos = self.simple_admin_listbox.index("insert")
            line_num = int(current_pos.split(".")[0])
            self.simple_admin_listbox.delete(f"{line_num}.0", f"{line_num}.end+1c")
        except Exception:
            messagebox.showinfo("Info", "Click on a line to select it, then click Remove")
    
    def _save_simple_admins(self):
        """Save simple admins to ServerSettingsAdminUsers.ini"""
        file_path = Path(self.simple_admin_path_entry.get())
        
        try:
            content = self.simple_admin_listbox.get("1.0", "end").strip()
            
            # Ensure directory exists
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            
            messagebox.showinfo("Success", f"Simple admins saved to:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")
    
    def _load_simple_admins(self):
        """Load simple admins from file"""
        self._load_simple_admins_from_file()
    
    def _load_simple_admins_from_file(self):
        """Load simple admins from ServerSettingsAdminUsers.ini"""
        file_path = Path(self.simple_admin_path_entry.get())
        self.simple_admin_listbox.delete("1.0", "end")
        
        if file_path.exists():
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                self.simple_admin_listbox.insert("1.0", content)
            except Exception:
                pass
    
    def _load_admin_users_from_file(self):
        """Load admin users from AdminUsers.ini"""
        file_path = Path(self.admin_path_entry.get())
        self.admin_listbox.delete("1.0", "end")
        
        if file_path.exists():
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                self.admin_listbox.insert("1.0", content)
            except Exception:
                pass
    
    def _get_admin_users_path(self) -> Path:
        """Get AdminUsers.ini path from entry"""
        return Path(self.admin_path_entry.get())
    
    def _load_admin_users(self):
        """Load admin users from AdminUsers.ini"""
        self._load_admin_users_from_file()
    
    def _add_admin(self):
        """Add new admin user"""
        steam_id = self.new_admin_entry.get().strip()
        if not steam_id:
            messagebox.showwarning("Warning", "Please enter a Steam ID")
            return
        
        # Get permissions
        perm = self.permissions_var.get()
        if perm == "All Permissions":
            permissions = "*"
        elif perm == "Custom...":
            permissions = messagebox.askstring("Permissions", "Enter permissions (comma separated):")
            if not permissions:
                return
        else:
            permissions = perm
        
        # Format: SteamID[Permissions]
        admin_line = f"{steam_id}[{permissions}]"
        
        # Add to listbox
        current = self.admin_listbox.get("1.0", "end").strip()
        if current:
            self.admin_listbox.insert("end", f"\n{admin_line}")
        else:
            self.admin_listbox.insert("1.0", admin_line)
        
        # Clear entry
        self.new_admin_entry.delete(0, "end")
    
    def _remove_admin(self):
        """Remove selected admin line"""
        try:
            # Get current cursor line
            current_pos = self.admin_listbox.index("insert")
            line_num = int(current_pos.split(".")[0])
            
            # Delete the line
            self.admin_listbox.delete(f"{line_num}.0", f"{line_num}.end+1c")
        except Exception:
            messagebox.showinfo("Info", "Click on a line to select it, then click Remove")
    
    def _save_admin_users(self):
        """Save admin users to AdminUsers.ini"""
        admin_path = self._get_admin_users_path()
        
        try:
            content = self.admin_listbox.get("1.0", "end").strip()
            
            # Ensure directory exists
            admin_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(admin_path, "w", encoding="utf-8") as f:
                f.write(content)
            
            messagebox.showinfo("Success", f"Admin users saved to:\n{admin_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save admin users: {str(e)}")
    
    def _load_ini_file(self):
        """Load settings from INI file in the entry path"""
        ini_path = Path(self.config_path_entry.get())
        
        if not ini_path.exists():
            messagebox.showerror("Error", f"File not found:\n{ini_path}\n\nPlease select a valid path using Browse button.")
            return
        
        try:
            self._parse_ini_file(ini_path)
            messagebox.showinfo("Success", f"Settings loaded from:\n{ini_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load settings: {str(e)}")
    
    def _parse_ini_file(self, ini_path: Path):
        """Parse SCUM ServerSettings.ini file and update settings"""
        if not ini_path.exists():
            raise FileNotFoundError(f"File not found: {ini_path}")
        
        with open(ini_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # SCUM INI format uses scum. prefix
        # Map INI keys to our settings keys
        mapping = {
            # Server Info
            "scum.ServerName": "server_name",
            "scum.ServerDescription": "server_description",
            "scum.ServerPassword": "server_password",
            "scum.ServerPlaystyle": "server_playstyle",
            "scum.WelcomeMessage": "welcome_message",
            "scum.MessageOfTheDay": "message_of_the_day",
            
            # General
            "scum.MaxPlayers": "max_players",
            "scum.HideKillNotification": "hide_kill_notification",
            "scum.AllowFirstPerson": "allow_first_person",
            "scum.AllowThirdPerson": "allow_third_person",
            "scum.AllowGlobalChat": "allow_global_chat",
            "scum.FameGainMultiplier": "fame_points_multiplier",
            "scum.DisableBaseBuilding": "disable_base_building",
            
            # World
            "scum.TimeOfDaySpeed": "time_speed",
            "scum.PuppetHealthMultiplier": "puppet_health",
            "scum.PuppetRunningSpeedMultiplier": "puppet_speed",
            "scum.ZombieDamageMultiplier": "puppet_damage",
            "scum.EncounterBaseCharacterAmountMultiplier": "puppet_spawn_rate",
            "scum.EncounterHordeBaseCharacterAmountMultiplier": "horde_size_multiplier",
            "scum.AnimalWorldEncounterSpawnWeightMultiplier": "animal_spawn_rate",
            "scum.CargoDropCooldownMinimum": "cargo_drop_min",
            "scum.CargoDropCooldownMaximum": "cargo_drop_max",
            
            # Respawn  
            "scum.AllowSectorRespawn": "allow_sector_respawn",
            "scum.AllowShelterRespawn": "allow_shelter_respawn",
            "scum.AllowSquadmateRespawn": "allow_squad_respawn",
            "scum.RandomRespawnInitialTime": "respawn_time",
            
            # Vehicles
            "scum.FuelDrainFromEngineMultiplier": "fuel_drain_multiplier",
            
            # Damage
            "scum.HumanToHumanDamageMultiplier": "pvp_damage_multiplier",
            
            # Features
            "scum.MaximumAmountOfElementsPerFlag": "max_elements_per_flag",
            "scum.BodySimulationSpeedMultiplier": "metabolism_speed",
            "scum.StaminaDrainOnJumpMultiplier": "stamina_drain",
        }
        
        for line in content.split("\n"):
            line = line.strip()
            if "=" in line and not line.startswith(";") and not line.startswith("["):
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()
                
                if key in mapping:
                    setting_key = mapping[key]
                    if setting_key in self.setting_widgets:
                        widget = self.setting_widgets[setting_key]
                        
                        # Convert value to appropriate type
                        if value.lower() in ("true", "false"):
                            widget.set(value.lower() == "true")
                        else:
                            try:
                                num_val = float(value)
                                widget.set(num_val)
                            except ValueError:
                                # It's a string value
                                widget.set(value)
    
    def _save_settings(self):
        """Save all game settings"""
        try:
            new_settings = {}
            
            for key, widget in self.setting_widgets.items():
                new_settings[key] = widget.get()
            
            # Get simple admin list
            simple_admins = self.simple_admin_listbox.get("1.0", "end").strip()
            if simple_admins:
                new_settings["admin_steam_ids"] = [a.strip() for a in simple_admins.split("\n") if a.strip()]
            else:
                new_settings["admin_steam_ids"] = []
            
            self.config.set("game_settings", new_settings)
            self.game_settings = new_settings
            
            # Also generate the actual config files
            self._generate_config_files()
            
            config_path = self._get_config_path()
            messagebox.showinfo("Success", f"Game settings saved to:\n{config_path}\n\nNote: Restart the server for changes to take effect.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {str(e)}")
    
    def _reset_defaults(self):
        """Reset to default settings"""
        if messagebox.askyesno("Confirm", "Reset all game settings to defaults?"):
            self.game_settings = self._get_default_game_settings()
            
            # Update all widgets
            for key, widget in self.setting_widgets.items():
                if key in self.game_settings:
                    widget.set(self.game_settings[key])
            
            messagebox.showinfo("Success", "Settings reset to defaults.")
    
    def _generate_config_files(self):
        """Generate actual SCUM config files"""
        # Use path from entry
        config_path = Path(self.config_path_entry.get())
        config_dir = config_path.parent
        
        if not config_dir.exists():
            config_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate ServerSettings.ini
        self._generate_server_settings_ini(config_dir)
    
    def _generate_server_settings_ini(self, config_dir: Path):
        """Update ServerSettings.ini file - only modify values we manage"""
        settings = self.game_settings
        config_file = config_dir / "ServerSettings.ini"
        
        # Read existing file if it exists
        existing_content = ""
        if config_file.exists():
            with open(config_file, "r", encoding="utf-8") as f:
                existing_content = f.read()
        
        # Map our settings to SCUM INI keys
        updates = {
            # Server Info
            "scum.ServerName": settings.get('server_name', 'SCUM Server'),
            "scum.ServerDescription": settings.get('server_description', 'Server Description'),
            "scum.ServerPassword": settings.get('server_password', ''),
            "scum.ServerPlaystyle": settings.get('server_playstyle', 'PVP'),
            "scum.MaxPlayers": int(settings.get('max_players', 64)),
            "scum.WelcomeMessage": settings.get('welcome_message', 'Welcome to our SCUM Server'),
            "scum.MessageOfTheDay": settings.get('message_of_the_day', 'This is the Message of the Day.'),
            
            # General
            "scum.FameGainMultiplier": settings.get('fame_points_multiplier', 1.0),
            "scum.HideKillNotification": str(not settings.get('kill_feed', True)),
            
            # World - Puppets
            "scum.PuppetHealthMultiplier": settings.get('puppet_health', 1.0),
            "scum.PuppetRunningSpeedMultiplier": settings.get('puppet_awareness', 1.0),
            "scum.EncounterBaseCharacterAmountMultiplier": settings.get('puppet_spawn_rate', 1.0),
            "scum.EncounterHordeBaseCharacterAmountMultiplier": settings.get('horde_size', 50) / 50.0,
            
            # World - Animals
            "scum.AnimalWorldEncounterSpawnWeightMultiplier": settings.get('animal_spawn_rate', 1.0),
            
            # World - Time
            "scum.TimeOfDaySpeed": settings.get('time_day_length', 60) / 60.0 * 3.84,
            
            # World - Cargo
            "scum.CargoDropCooldownMinimum": settings.get('cargo_drop_interval', 3600) / 60.0,
            "scum.CargoDropCooldownMaximum": settings.get('cargo_drop_interval', 3600) / 60.0 * 1.33,
            
            # Features - Building
            "scum.MaximumAmountOfElementsPerFlag": settings.get('max_buildings_per_player', 3) * 100,
            
            # Features - Metabolism
            "scum.BodySimulationSpeedMultiplier": settings.get('metabolism_speed', 1.0) * 3.84,
            "scum.StaminaDrainOnJumpMultiplier": settings.get('stamina_drain', 1.0),
            "scum.StaminaDrainOnClimbMultiplier": settings.get('stamina_drain', 1.0),
            
            # Damage - PVP damage based on playstyle
            "scum.HumanToHumanDamageMultiplier": 1.0 if settings.get('server_playstyle', 'PVP') == 'PVP' else 0.0,
            "scum.ZombieDamageMultiplier": settings.get('puppet_damage', 1.0),
            
            # Respawn
            "scum.AllowSectorRespawn": str(settings.get('respawn_type', 'Random') in ['Sector', 'Random']),
            "scum.AllowShelterRespawn": str('Shelter' in settings.get('respawn_type', 'Random')),
            "scum.AllowSquadmateRespawn": str('Squad' in settings.get('respawn_type', 'Random')),
            "scum.RandomRespawnInitialTime": float(settings.get('respawn_time', 30)),
            "scum.SectorRespawnInitialTime": float(settings.get('respawn_time', 30)) * 2,
        }
        
        # Update existing content or create new
        if existing_content:
            lines = existing_content.split("\n")
            new_lines = []
            
            for line in lines:
                modified = False
                for key, value in updates.items():
                    if line.strip().startswith(key + "="):
                        # Format value properly
                        if isinstance(value, bool):
                            new_lines.append(f"{key}={str(value)}")
                        elif isinstance(value, float):
                            new_lines.append(f"{key}={value:.6f}")
                        elif isinstance(value, int):
                            new_lines.append(f"{key}={value}")
                        else:
                            # String value
                            new_lines.append(f"{key}={value}")
                        modified = True
                        break
                
                if not modified:
                    new_lines.append(line)
            
            content = "\n".join(new_lines)
        else:
            # Create minimal file if doesn't exist
            content = f"""; ServerSettings.ini - Modified by SCUM Server Manager
[General]
scum.FameGainMultiplier={settings.get('fame_points_multiplier', 1.0):.6f}

[World]
scum.PuppetHealthMultiplier={settings.get('puppet_health', 1.0):.6f}
scum.EncounterBaseCharacterAmountMultiplier={settings.get('puppet_spawn_rate', 1.0):.6f}
scum.TimeOfDaySpeed={settings.get('time_day_length', 60) / 60.0 * 3.84:.6f}

[Respawn]
scum.RandomRespawnInitialTime={float(settings.get('respawn_time', 30)):.6f}

[Damage]
scum.ZombieDamageMultiplier={settings.get('puppet_damage', 1.0):.6f}

[Features]
scum.BodySimulationSpeedMultiplier={settings.get('metabolism_speed', 1.0) * 3.84:.6f}
"""
        
        with open(config_file, "w", encoding="utf-8") as f:
            f.write(content)
