"""Controller info tab."""

import tkinter as tk
from tkinter import ttk
from typing import Optional, List
from base_tab import BaseTab
from models import Theme, ControllerInfo
from ui_components import ToolTip


class ControllerInfoTab(BaseTab):
    """Tab displaying controller information and selection."""
    
    def __init__(self, parent: ttk.Frame):
        """Initialize the controller info tab."""
        self.controller_listbox: Optional[tk.Listbox] = None
        self.info_text: Optional[tk.Text] = None
        self.on_controller_select_callback = None
        self.on_refresh_callback = None
        super().__init__(parent)
    
    def _setup_ui(self):
        """Setup the UI for the controller info tab."""
        # Left panel - Controller list
        left_panel = ttk.Frame(self.parent)
        left_panel.pack(side='left', fill='both', expand=True, padx=(10, 5), pady=10)
        
        list_frame = ttk.LabelFrame(left_panel, text="🎮 Connected Controllers", padding=10)
        list_frame.pack(fill='both', expand=True)
        
        # Scrollable listbox
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.controller_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            height=10,
            font=('Arial', 10),
            selectbackground='#3498db',
            selectforeground='white',
            relief='flat',
            borderwidth=0
        )
        self.controller_listbox.pack(fill='both', expand=True, pady=(0, 10))
        self.controller_listbox.bind('<<ListboxSelect>>', self._on_select)
        scrollbar.config(command=self.controller_listbox.yview)
        
        # Button frame
        btn_frame = ttk.Frame(list_frame)
        btn_frame.pack(fill='x')
        
        refresh_btn = ttk.Button(
            btn_frame,
            text="🔄 Refresh (F5)",
            command=self._on_refresh,
            style='Primary.TButton'
        )
        refresh_btn.pack(side='left', padx=(0, 5))
        ToolTip(refresh_btn, "Scan for connected controllers")
        
        auto_detect_var = tk.BooleanVar(value=False)
        auto_detect_check = ttk.Checkbutton(btn_frame, text="Auto-detect", variable=auto_detect_var)
        auto_detect_check.pack(side='left')
        ToolTip(auto_detect_check, "Automatically detect controller changes")
        
        # Right panel - Controller details
        right_panel = ttk.Frame(self.parent)
        right_panel.pack(side='right', fill='both', expand=True, padx=(5, 10), pady=10)
        
        info_display = ttk.LabelFrame(right_panel, text="📊 Controller Details", padding=10)
        info_display.pack(fill='both', expand=True)
        
        # Scrollable text
        info_scroll = ttk.Scrollbar(info_display)
        info_scroll.pack(side='right', fill='y')
        
        self.info_text = tk.Text(
            info_display,
            height=10,
            wrap='word',
            state='disabled',
            font=('Consolas', 9),
            yscrollcommand=info_scroll.set,
            relief='flat',
            borderwidth=0,
            padx=10,
            pady=10
        )
        self.info_text.pack(fill='both', expand=True)
        info_scroll.config(command=self.info_text.yview)
        
        # Configure text tags
        self.info_text.tag_configure('key', foreground='#2c3e50', font=('Consolas', 9, 'bold'))
        self.info_text.tag_configure('value', foreground='#3498db')
    
    def update_theme(self, theme: Theme):
        """Update the tab's theme."""
        super().update_theme(theme)
        
        if self.info_text:
            self.info_text.configure(bg=theme.card_bg, fg=theme.text, insertbackground=theme.text)
        
        if self.controller_listbox:
            self.controller_listbox.configure(
                bg=theme.card_bg,
                fg=theme.text,
                selectbackground=theme.accent,
                selectforeground=theme.button_text
            )
    
    def set_controller_select_callback(self, callback):
        """Set callback for when a controller is selected."""
        self.on_controller_select_callback = callback
    
    def set_refresh_callback(self, callback):
        """Set callback for when refresh is clicked."""
        self.on_refresh_callback = callback
    
    def update_controller_list(self, controllers: List[str]):
        """
        Update the controller list display.
        
        Args:
            controllers: List of controller names.
        """
        if not self.controller_listbox:
            return
        
        self.controller_listbox.delete(0, tk.END)
        
        if not controllers:
            self.controller_listbox.insert(tk.END, "No controllers detected")
            return
        
        for i, name in enumerate(controllers):
            self.controller_listbox.insert(tk.END, f"🎮 Controller {i}: {name}")
    
    def display_controller_info(self, info: Optional[ControllerInfo]):
        """
        Display controller information.
        
        Args:
            info: Controller information to display.
        """
        if not self.info_text:
            return
        
        self.info_text.config(state='normal')
        self.info_text.delete(1.0, tk.END)
        
        if not info:
            self.info_text.config(state='disabled')
            return
        
        info_data = [
            ("Name", info.name),
            ("ID", str(info.id)),
            ("GUID", info.guid),
            ("Axes", str(info.num_axes)),
            ("Buttons", str(info.num_buttons)),
            ("Hats (D-Pads)", str(info.num_hats)),
            ("Power Level", str(info.power_level))
        ]
        
        self.info_text.insert(tk.END, "╔═══════════════════════════════════╗\n", 'key')
        self.info_text.insert(tk.END, "║     CONTROLLER INFORMATION        ║\n", 'key')
        self.info_text.insert(tk.END, "╠═══════════════════════════════════╣\n", 'key')
        
        for key, value in info_data:
            self.info_text.insert(tk.END, f"  {key}: ", 'key')
            self.info_text.insert(tk.END, f"{value}\n", 'value')
        
        self.info_text.insert(tk.END, "╚═══════════════════════════════════╝\n", 'key')
        
        self.info_text.config(state='disabled')
    
    def select_controller(self, index: int):
        """Programmatically select a controller."""
        if self.controller_listbox and 0 <= index < self.controller_listbox.size():
            self.controller_listbox.selection_clear(0, tk.END)
            self.controller_listbox.selection_set(index)
    
    def _on_select(self, event):
        """Handle controller selection."""
        selection = self.controller_listbox.curselection()
        if selection and self.on_controller_select_callback:
            self.on_controller_select_callback(selection[0])
    
    def _on_refresh(self):
        """Handle refresh button click."""
        if self.on_refresh_callback:
            self.on_refresh_callback()
