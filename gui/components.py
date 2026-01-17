"""
Custom UI Components for SCUM Server Manager
"""
import customtkinter as ctk
from typing import Callable, Optional
from config import THEME


class GlowButton(ctk.CTkButton):
    """Custom button with glow effect"""
    
    def __init__(self, master, text: str, command: Callable = None, 
                 color: str = "primary", width: int = 140, height: int = 40, **kwargs):
        
        colors = {
            "primary": (THEME["accent_primary"], "#00cc6a"),
            "secondary": (THEME["accent_secondary"], "#cc5528"),
            "warning": (THEME["accent_warning"], "#cc921f"),
            "error": (THEME["accent_error"], "#cc2952"),
        }
        
        fg_color, hover_color = colors.get(color, colors["primary"])
        text_color = THEME["bg_dark"] if color == "primary" else THEME["text_primary"]
        
        super().__init__(
            master,
            text=text,
            command=command,
            width=width,
            height=height,
            fg_color=fg_color,
            hover_color=hover_color,
            text_color=text_color,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            corner_radius=8,
            **kwargs
        )


class OutlineButton(ctk.CTkButton):
    """Button with outline style"""
    
    def __init__(self, master, text: str, command: Callable = None,
                 color: str = "primary", width: int = 140, height: int = 40, **kwargs):
        
        colors = {
            "primary": THEME["accent_primary"],
            "secondary": THEME["accent_secondary"],
            "warning": THEME["accent_warning"],
            "error": THEME["accent_error"],
        }
        
        border_color = colors.get(color, colors["primary"])
        
        super().__init__(
            master,
            text=text,
            command=command,
            width=width,
            height=height,
            fg_color="transparent",
            hover_color=THEME["bg_light"],
            text_color=border_color,
            border_color=border_color,
            border_width=2,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            corner_radius=8,
            **kwargs
        )


class StatusCard(ctk.CTkFrame):
    """Card showing server status with icon"""
    
    def __init__(self, master, title: str, value: str = "-", icon: str = "●", **kwargs):
        super().__init__(
            master,
            fg_color=THEME["bg_medium"],
            corner_radius=12,
            **kwargs
        )
        
        self.grid_columnconfigure(0, weight=1)
        
        # Icon
        self.icon_label = ctk.CTkLabel(
            self,
            text=icon,
            font=ctk.CTkFont(size=28),
            text_color=THEME["accent_primary"]
        )
        self.icon_label.grid(row=0, column=0, pady=(15, 5))
        
        # Value
        self.value_label = ctk.CTkLabel(
            self,
            text=value,
            font=ctk.CTkFont(family="Consolas", size=20, weight="bold"),
            text_color=THEME["text_primary"]
        )
        self.value_label.grid(row=1, column=0, pady=2)
        
        # Title
        self.title_label = ctk.CTkLabel(
            self,
            text=title,
            font=ctk.CTkFont(size=12),
            text_color=THEME["text_secondary"]
        )
        self.title_label.grid(row=2, column=0, pady=(2, 15))
    
    def set_value(self, value: str, color: str = None):
        """Update the displayed value"""
        self.value_label.configure(text=value)
        if color:
            self.value_label.configure(text_color=color)
    
    def set_icon_color(self, color: str):
        """Update icon color"""
        self.icon_label.configure(text_color=color)


class ConsoleOutput(ctk.CTkFrame):
    """Console-style text output widget"""
    
    def __init__(self, master, height: int = 300, **kwargs):
        super().__init__(
            master,
            fg_color=THEME["bg_dark"],
            corner_radius=8,
            **kwargs
        )
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Text widget
        self.textbox = ctk.CTkTextbox(
            self,
            height=height,
            fg_color=THEME["bg_dark"],
            text_color=THEME["accent_primary"],
            font=ctk.CTkFont(family="Consolas", size=12),
            corner_radius=8,
            border_width=1,
            border_color=THEME["border_color"],
            wrap="word"
        )
        self.textbox.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
        self.textbox.configure(state="disabled")
        
        self._max_lines = 1000
        self._line_count = 0
    
    def append(self, text: str, color: str = None):
        """Append text to console"""
        self.textbox.configure(state="normal")
        
        # Add timestamp
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Add new line if needed
        if self._line_count > 0:
            self.textbox.insert("end", "\n")
        
        self.textbox.insert("end", f"[{timestamp}] {text}")
        self._line_count += 1
        
        # Limit lines
        if self._line_count > self._max_lines:
            self.textbox.delete("1.0", "2.0")
            self._line_count -= 1
        
        self.textbox.see("end")
        self.textbox.configure(state="disabled")
    
    def clear(self):
        """Clear console"""
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")
        self.textbox.configure(state="disabled")
        self._line_count = 0


class ProgressCard(ctk.CTkFrame):
    """Simple progress bar without text overlay"""
    
    def __init__(self, master, title: str = "Progress", **kwargs):
        super().__init__(
            master,
            fg_color=THEME["bg_medium"],
            corner_radius=12,
            **kwargs
        )
        
        self.grid_columnconfigure(0, weight=1)
        
        # State
        self._current_percent = 0
        
        # Title
        self.title_label = ctk.CTkLabel(
            self,
            text=title,
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=THEME["text_primary"]
        )
        self.title_label.grid(row=0, column=0, sticky="w", padx=20, pady=(15, 10))
        
        # Progress bar only (no text)
        self.progress_bar = ctk.CTkProgressBar(
            self,
            height=12,
            fg_color=THEME["bg_dark"],
            progress_color=THEME["accent_primary"],
            corner_radius=6
        )
        self.progress_bar.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 15))
        self.progress_bar.set(0)
    
    def update_progress(self, status: str, percent: int):
        """Update progress display (status is ignored, shown in console)"""
        self._current_percent = percent
        self.progress_bar.set(percent / 100)
        
        # Change color based on progress
        if percent >= 100:
            self.progress_bar.configure(progress_color=THEME["success"])
        elif "error" in status.lower() or "failed" in status.lower():
            self.progress_bar.configure(progress_color=THEME["accent_error"])
        elif percent > 0:
            self.progress_bar.configure(progress_color=THEME["accent_primary"])
    
    def reset(self):
        """Reset progress"""
        self._current_percent = 0
        self.progress_bar.set(0)
        self.progress_bar.configure(progress_color=THEME["accent_primary"])


class SettingEntry(ctk.CTkFrame):
    """Setting entry with label"""
    
    def __init__(self, master, label: str, default: str = "", 
                 placeholder: str = "", width: int = 300, show: str = None, **kwargs):
        super().__init__(
            master,
            fg_color="transparent",
            **kwargs
        )
        
        # Label
        self.label = ctk.CTkLabel(
            self,
            text=label,
            font=ctk.CTkFont(size=13),
            text_color=THEME["text_secondary"],
            width=150,
            anchor="w"
        )
        self.label.pack(side="left", padx=(0, 10))
        
        # Entry
        self.entry = ctk.CTkEntry(
            self,
            width=width,
            height=36,
            fg_color=THEME["bg_dark"],
            border_color=THEME["border_color"],
            text_color=THEME["text_primary"],
            placeholder_text=placeholder,
            font=ctk.CTkFont(size=13),
            corner_radius=6
        )
        if show:
            self.entry.configure(show=show)
        if default:
            self.entry.insert(0, default)
        self.entry.pack(side="left", fill="x", expand=True)
    
    def get(self) -> str:
        """Get entry value"""
        return self.entry.get()
    
    def set(self, value: str):
        """Set entry value"""
        self.entry.delete(0, "end")
        self.entry.insert(0, value)


class SettingSwitch(ctk.CTkFrame):
    """Setting switch with label"""
    
    def __init__(self, master, label: str, default: bool = False, **kwargs):
        super().__init__(
            master,
            fg_color="transparent",
            **kwargs
        )
        
        # Label
        self.label = ctk.CTkLabel(
            self,
            text=label,
            font=ctk.CTkFont(size=13),
            text_color=THEME["text_secondary"],
            width=150,
            anchor="w"
        )
        self.label.pack(side="left", padx=(0, 10))
        
        # Switch
        self.switch = ctk.CTkSwitch(
            self,
            text="",
            fg_color=THEME["bg_dark"],
            progress_color=THEME["accent_primary"],
            button_color=THEME["text_primary"],
            button_hover_color=THEME["accent_primary"]
        )
        if default:
            self.switch.select()
        self.switch.pack(side="left")
    
    def get(self) -> bool:
        """Get switch state"""
        return self.switch.get() == 1
    
    def set(self, value: bool):
        """Set switch state"""
        if value:
            self.switch.select()
        else:
            self.switch.deselect()


class SectionHeader(ctk.CTkFrame):
    """Section header with line"""
    
    def __init__(self, master, text: str, **kwargs):
        super().__init__(
            master,
            fg_color="transparent",
            **kwargs
        )
        
        self.grid_columnconfigure(1, weight=1)
        
        # Title
        self.title = ctk.CTkLabel(
            self,
            text=text,
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=THEME["accent_primary"]
        )
        self.title.grid(row=0, column=0, sticky="w", padx=(0, 15))
        
        # Line
        self.line = ctk.CTkFrame(
            self,
            height=2,
            fg_color=THEME["border_color"]
        )
        self.line.grid(row=0, column=1, sticky="ew")


class Sidebar(ctk.CTkFrame):
    """Navigation sidebar"""
    
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=THEME["bg_medium"],
            corner_radius=0,
            width=220,
            **kwargs
        )
        
        self.buttons = {}
        self._current_page = None
        self._page_callback = None
    
    def set_page_callback(self, callback: Callable[[str], None]):
        """Set callback for page changes"""
        self._page_callback = callback
    
    def add_button(self, page_id: str, text: str, icon: str = ""):
        """Add navigation button"""
        btn = ctk.CTkButton(
            self,
            text=f"  {icon}  {text}" if icon else text,
            command=lambda: self._select_page(page_id),
            fg_color="transparent",
            hover_color=THEME["bg_light"],
            text_color=THEME["text_secondary"],
            anchor="w",
            height=45,
            font=ctk.CTkFont(size=14),
            corner_radius=8
        )
        btn.pack(fill="x", padx=10, pady=3)
        self.buttons[page_id] = btn
        
        if self._current_page is None:
            self._select_page(page_id)
    
    def _select_page(self, page_id: str):
        """Select a page"""
        # Update button styles
        for pid, btn in self.buttons.items():
            if pid == page_id:
                btn.configure(
                    fg_color=THEME["bg_light"],
                    text_color=THEME["accent_primary"]
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=THEME["text_secondary"]
                )
        
        self._current_page = page_id
        
        if self._page_callback:
            self._page_callback(page_id)
