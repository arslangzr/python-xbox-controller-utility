"""Input monitor tab."""

import tkinter as tk
from tkinter import ttk
from typing import Dict, Any
from base_tab import BaseTab
from models import Theme
from ui_components import ToolTip


class InputMonitorTab(BaseTab):
    """Tab for monitoring controller inputs."""
    
    def __init__(self, parent: ttk.Frame):
        """Initialize the input monitor tab."""
        self.axes_labels = {}
        self.button_indicators = {}
        self.dpad_indicators = {}
        super().__init__(parent)
    
    def _setup_ui(self):
        """Setup the UI for the input monitor tab."""
        main_container = ttk.Frame(self.parent, padding=10)
        main_container.pack(fill='both', expand=True)
        
        # Axes display
        axes_frame = ttk.LabelFrame(main_container, text="🕹️ Analog Sticks & Triggers", padding=15)
        axes_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        axes_info = [
            ("Left Stick X", "🔵", "#3498db"),
            ("Left Stick Y", "🔵", "#3498db"),
            ("Right Stick X", "🔴", "#e74c3c"),
            ("Right Stick Y", "🔴", "#e74c3c"),
            ("Left Trigger", "⬅️", "#2ecc71"),
            ("Right Trigger", "➡️", "#2ecc71")
        ]
        
        for i, (name, icon, color) in enumerate(axes_info):
            frame = ttk.Frame(axes_frame)
            frame.grid(row=i, column=0, columnspan=3, sticky='ew', pady=3)
            axes_frame.grid_columnconfigure(1, weight=1)
            
            ttk.Label(frame, text=f"{icon} {name}:", width=18, font=('Arial', 9, 'bold')).pack(side='left', padx=(0, 10))
            
            label = ttk.Label(frame, text="0.000", width=8, font=('Consolas', 10), foreground=color)
            label.pack(side='left', padx=(0, 10))
            
            progress = ttk.Progressbar(frame, length=250, mode='determinate')
            progress.pack(side='left', fill='x', expand=True)
            
            canvas = tk.Canvas(frame, width=30, height=20, highlightthickness=0, bg='#f5f6fa')
            canvas.pack(side='right', padx=(10, 0))
            indicator = canvas.create_rectangle(5, 5, 25, 15, fill='#95a5a6', outline='')
            
            self.axes_labels[i] = {
                'value': label,
                'progress': progress,
                'canvas': canvas,
                'indicator': indicator,
                'color': color
            }
        
        # Buttons display
        buttons_frame = ttk.LabelFrame(main_container, text="🎮 Buttons & D-Pad", padding=15)
        buttons_frame.pack(fill='both', expand=True)
        
        button_layout = [
            ("A", 0, "🅰️", "#27ae60"),
            ("B", 1, "🅱️", "#e74c3c"),
            ("X", 2, "❌", "#3498db"),
            ("Y", 3, "🆈", "#f39c12"),
            ("LB", 4, "L", "#95a5a6"),
            ("RB", 5, "R", "#95a5a6"),
            ("Back", 6, "◀", "#7f8c8d"),
            ("Start", 7, "▶", "#7f8c8d"),
            ("L3", 8, "L3", "#2c3e50"),
            ("R3", 9, "R3", "#2c3e50")
        ]
        
        for name, index, icon, color in button_layout:
            btn_frame = ttk.Frame(buttons_frame)
            btn_frame.grid(row=index // 5, column=index % 5, padx=8, pady=8)
            
            label = tk.Label(
                btn_frame,
                text=f"{icon}\n{name}",
                width=10,
                height=3,
                relief='raised',
                bg='#ffffff',
                fg='#7f8c8d',
                font=('Arial', 9, 'bold'),
                borderwidth=2
            )
            label.pack()
            
            self.button_indicators[index] = {'label': label, 'color': color}
        
        # D-Pad section
        dpad_frame = ttk.LabelFrame(buttons_frame, text="D-Pad", padding=10)
        dpad_frame.grid(row=2, column=0, columnspan=5, pady=(15, 0), sticky='ew')
        
        dpad_container = tk.Frame(dpad_frame, bg='#f5f6fa')
        dpad_container.pack()
        
        # Create D-Pad buttons
        dpad_buttons = [
            ('up', 0, 1, "⬆️\nUp"),
            ('left', 1, 0, "⬅️\nLeft"),
            ('right', 1, 2, "➡️\nRight"),
            ('down', 2, 1, "⬇️\nDown")
        ]
        
        for direction, row, col, text in dpad_buttons:
            btn = tk.Label(
                dpad_container,
                text=text,
                width=8,
                height=2,
                relief='raised',
                bg='#ffffff',
                fg='#7f8c8d',
                font=('Arial', 9, 'bold'),
                borderwidth=2
            )
            btn.grid(row=row, column=col, padx=2, pady=2)
            self.dpad_indicators[direction] = {'label': btn, 'color': '#34495e'}
        
        # Center indicator
        center_label = tk.Label(
            dpad_container,
            text="D-PAD",
            width=8,
            height=2,
            bg='#dcdde1',
            fg='#7f8c8d',
            font=('Arial', 8, 'bold')
        )
        center_label.grid(row=1, column=1, padx=2, pady=2)
    
    def update_theme(self, theme: Theme):
        """Update the tab's theme."""
        super().update_theme(theme)
        
        # Update axes canvases
        for axis_info in self.axes_labels.values():
            axis_info['canvas'].configure(bg=theme.bg)
        
        # Update button indicators
        for btn_info in self.button_indicators.values():
            if btn_info['label']['relief'] == 'raised':
                btn_info['label'].configure(bg=theme.card_bg, fg=theme.text_secondary)
        
        # Update D-Pad indicators
        for dpad_info in self.dpad_indicators.values():
            if dpad_info['label']['relief'] == 'raised':
                dpad_info['label'].configure(bg=theme.card_bg, fg=theme.text_secondary)
    
    def update_inputs(self, input_data: Dict[str, Any]):
        """
        Update input displays based on controller data.
        
        Args:
            input_data: Dictionary containing axes, buttons, and hats data.
        """
        # Update axes
        axes = input_data.get('axes', [])
        for i, value in enumerate(axes[:6]):
            if i in self.axes_labels:
                self.axes_labels[i]['value'].config(text=f"{value:.3f}")
                progress_value = (value + 1) * 50
                self.axes_labels[i]['progress']['value'] = progress_value
                
                color = self.axes_labels[i]['color'] if abs(value) > 0.1 else '#95a5a6'
                self.axes_labels[i]['canvas'].itemconfig(self.axes_labels[i]['indicator'], fill=color)
        
        # Update buttons
        buttons = input_data.get('buttons', [])
        for i, pressed in enumerate(buttons[:10]):
            if i in self.button_indicators:
                btn_info = self.button_indicators[i]
                
                if pressed:
                    btn_info['label'].config(
                        bg=btn_info['color'],
                        fg='white',
                        relief='sunken',
                        borderwidth=3
                    )
                else:
                    btn_info['label'].config(
                        bg=self.theme.card_bg if self.theme else '#ffffff',
                        fg=self.theme.text_secondary if self.theme else '#7f8c8d',
                        relief='raised',
                        borderwidth=2
                    )
        
        # Update D-Pad
        hats = input_data.get('hats', [])
        if hats:
            hat = hats[0]
            self._update_dpad(hat)
    
    def _update_dpad(self, hat: tuple):
        """Update D-Pad display."""
        theme_card_bg = self.theme.card_bg if self.theme else '#ffffff'
        theme_text_secondary = self.theme.text_secondary if self.theme else '#7f8c8d'
        
        # Up
        if hat[1] == 1:
            self.dpad_indicators['up']['label'].config(
                bg=self.dpad_indicators['up']['color'],
                fg='white',
                relief='sunken',
                borderwidth=3
            )
        else:
            self.dpad_indicators['up']['label'].config(
                bg=theme_card_bg,
                fg=theme_text_secondary,
                relief='raised',
                borderwidth=2
            )
        
        # Down
        if hat[1] == -1:
            self.dpad_indicators['down']['label'].config(
                bg=self.dpad_indicators['down']['color'],
                fg='white',
                relief='sunken',
                borderwidth=3
            )
        else:
            self.dpad_indicators['down']['label'].config(
                bg=theme_card_bg,
                fg=theme_text_secondary,
                relief='raised',
                borderwidth=2
            )
        
        # Left
        if hat[0] == -1:
            self.dpad_indicators['left']['label'].config(
                bg=self.dpad_indicators['left']['color'],
                fg='white',
                relief='sunken',
                borderwidth=3
            )
        else:
            self.dpad_indicators['left']['label'].config(
                bg=theme_card_bg,
                fg=theme_text_secondary,
                relief='raised',
                borderwidth=2
            )
        
        # Right
        if hat[0] == 1:
            self.dpad_indicators['right']['label'].config(
                bg=self.dpad_indicators['right']['color'],
                fg='white',
                relief='sunken',
                borderwidth=3
            )
        else:
            self.dpad_indicators['right']['label'].config(
                bg=theme_card_bg,
                fg=theme_text_secondary,
                relief='raised',
                borderwidth=2
            )
