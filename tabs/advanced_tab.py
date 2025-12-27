"""Advanced features tab."""

import tkinter as tk
from tkinter import ttk, messagebox
from base_tab import BaseTab
from models import Theme, SessionStatistics
from ui_components import ToolTip


class AdvancedTab(BaseTab):
    """Tab for advanced features and statistics."""
    
    def __init__(self, parent: ttk.Frame):
        """Initialize the advanced tab."""
        self.battery_canvas = None
        self.battery_label = None
        self.stats_text = None
        
        self.on_check_battery_callback = None
        self.on_test_buttons_callback = None
        self.on_calibration_callback = None
        self.on_reset_callback = None
        
        super().__init__(parent)
    
    def _setup_ui(self):
        """Setup the UI for the advanced tab."""
        main_container = ttk.Frame(self.parent, padding=15)
        main_container.pack(fill='both', expand=True)
        
        # Left column
        left_column = ttk.Frame(main_container)
        left_column.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # Battery status
        battery_frame = ttk.LabelFrame(left_column, text="🔋 Power Information", padding=15)
        battery_frame.pack(fill='x', pady=(0, 10))
        
        self.battery_canvas = tk.Canvas(battery_frame, width=100, height=40, highlightthickness=0, bg='#f0f0f0')
        self.battery_canvas.pack(pady=(0, 10))
        self._draw_battery(50)
        
        self.battery_label = ttk.Label(battery_frame, text="Battery: Unknown", font=("Arial", 12), style='Info.TLabel')
        self.battery_label.pack(pady=5)
        
        check_battery_btn = ttk.Button(
            battery_frame,
            text="🔍 Check Battery",
            command=self._on_check_battery,
            style='Primary.TButton'
        )
        check_battery_btn.pack()
        ToolTip(check_battery_btn, "Check controller battery status")
        
        # Controller testing
        test_frame = ttk.LabelFrame(left_column, text="🔧 Testing Tools", padding=15)
        test_frame.pack(fill='x', pady=(0, 10))
        
        test_buttons = [
            ("🎯 Test All Buttons", self._on_test_buttons, "Monitor button input"),
            ("📏 Calibration Info", self._on_calibration, "View calibration data"),
            ("🔄 Reset Controller", self._on_reset, "Stop vibration and reset")
        ]
        
        for text, command, tooltip in test_buttons:
            btn = ttk.Button(test_frame, text=text, command=command, width=25)
            btn.pack(pady=3, fill='x')
            ToolTip(btn, tooltip)
        
        # Right column - Statistics
        right_column = ttk.Frame(main_container)
        right_column.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        stats_frame = ttk.LabelFrame(right_column, text="📊 Session Statistics", padding=15)
        stats_frame.pack(fill='both', expand=True)
        
        stats_scroll = ttk.Scrollbar(stats_frame)
        stats_scroll.pack(side='right', fill='y')
        
        self.stats_text = tk.Text(
            stats_frame,
            height=12,
            wrap='word',
            state='disabled',
            font=('Consolas', 9),
            yscrollcommand=stats_scroll.set,
            relief='flat',
            borderwidth=0,
            padx=10,
            pady=10
        )
        self.stats_text.pack(fill='both', expand=True)
        stats_scroll.config(command=self.stats_text.yview)
        
        self.stats_text.tag_configure('header', foreground='#2c3e50', font=('Consolas', 10, 'bold'))
        self.stats_text.tag_configure('data', foreground='#3498db')
    
    def update_theme(self, theme: Theme):
        """Update the tab's theme."""
        super().update_theme(theme)
        
        if self.stats_text:
            self.stats_text.configure(bg=theme.card_bg, fg=theme.text, insertbackground=theme.text)
        
        if self.battery_canvas:
            self.battery_canvas.configure(bg=theme.card_bg)
    
    def set_check_battery_callback(self, callback):
        """Set callback for check battery button."""
        self.on_check_battery_callback = callback
    
    def set_test_buttons_callback(self, callback):
        """Set callback for test buttons button."""
        self.on_test_buttons_callback = callback
    
    def set_calibration_callback(self, callback):
        """Set callback for calibration info button."""
        self.on_calibration_callback = callback
    
    def set_reset_callback(self, callback):
        """Set callback for reset button."""
        self.on_reset_callback = callback
    
    def update_battery_display(self, power_level: int):
        """
        Update battery display.
        
        Args:
            power_level: Power level constant from pygame.
        """
        import pygame
        
        power_mapping = {
            -1: ("Unknown", 50),
            0: ("Empty", 5),
            1: ("Low", 25),
            2: ("Medium", 60),
            3: ("Full", 95),
            4: ("Wired", 100)
        }
        
        try:
            power_dict = {
                pygame.JOYSTICK_POWER_UNKNOWN: ("Unknown", 50),
                pygame.JOYSTICK_POWER_EMPTY: ("Empty", 5),
                pygame.JOYSTICK_POWER_LOW: ("Low", 25),
                pygame.JOYSTICK_POWER_MEDIUM: ("Medium", 60),
                pygame.JOYSTICK_POWER_FULL: ("Full", 95),
                pygame.JOYSTICK_POWER_WIRED: ("Wired", 100)
            }
            power_status, percentage = power_dict.get(power_level, ("Unknown", 50))
        except AttributeError:
            power_status, percentage = power_mapping.get(power_level, ("Unknown", 50))
        
        self.battery_label.config(text=f"Battery: {power_status}")
        self._draw_battery(percentage)
    
    def update_statistics(self, controller_name: str, num_axes: int, num_buttons: int,
                         num_hats: int, is_monitoring: bool, is_vibrating: bool,
                         stats: SessionStatistics):
        """
        Update statistics display.
        
        Args:
            controller_name: Name of the controller.
            num_axes: Number of axes.
            num_buttons: Number of buttons.
            num_hats: Number of hats.
            is_monitoring: Whether monitoring is active.
            is_vibrating: Whether vibration is active.
            stats: Session statistics object.
        """
        hours, minutes, seconds = stats.elapsed_time()
        left_intensity = 0
        right_intensity = 0
        
        stats_text = f"╔═══════════════════════════╗\n"
        stats_text += f"║  SESSION INFORMATION      ║\n"
        stats_text += f"╠═══════════════════════════╣\n"
        stats_text += f"  Session Time: {hours:02d}:{minutes:02d}:{seconds:02d}\n"
        stats_text += f"  Controller: {controller_name[:20]}\n"
        stats_text += f"  Status: {'🟢 Active' if is_monitoring else '🔴 Inactive'}\n"
        stats_text += f"\n"
        stats_text += f"╔═══════════════════════════╗\n"
        stats_text += f"║  CONTROLLER METRICS       ║\n"
        stats_text += f"╠═══════════════════════════╣\n"
        stats_text += f"  Axes: {num_axes}\n"
        stats_text += f"  Buttons: {num_buttons}\n"
        stats_text += f"  Hats: {num_hats}\n"
        stats_text += f"\n"
        stats_text += f"╔═══════════════════════════╗\n"
        stats_text += f"║  VIBRATION STATUS         ║\n"
        stats_text += f"╠═══════════════════════════╣\n"
        stats_text += f"  Status: {'🟢 ON' if is_vibrating else '🔴 OFF'}\n"
        
        self.stats_text.config(state='normal')
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, stats_text)
        self.stats_text.config(state='disabled')
    
    def _draw_battery(self, percentage: int):
        """Draw battery indicator."""
        if not self.battery_canvas:
            return
        
        self.battery_canvas.delete('all')
        
        # Battery outline
        self.battery_canvas.create_rectangle(10, 10, 80, 30, outline='#2c3e50', width=2)
        self.battery_canvas.create_rectangle(80, 15, 85, 25, fill='#2c3e50', outline='')
        
        # Battery fill
        if percentage > 60:
            color = '#27ae60'
        elif percentage > 20:
            color = '#f39c12'
        else:
            color = '#e74c3c'
        
        fill_width = int((percentage / 100) * 65)
        self.battery_canvas.create_rectangle(12, 12, 12 + fill_width, 28, fill=color, outline='')
        
        # Percentage text
        self.battery_canvas.create_text(45, 20, text=f"{percentage}%", font=('Arial', 10, 'bold'), fill='white')
    
    def _on_check_battery(self):
        """Handle check battery button click."""
        if self.on_check_battery_callback:
            self.on_check_battery_callback()
    
    def _on_test_buttons(self):
        """Handle test buttons button click."""
        if self.on_test_buttons_callback:
            self.on_test_buttons_callback()
    
    def _on_calibration(self):
        """Handle calibration info button click."""
        if self.on_calibration_callback:
            self.on_calibration_callback()
    
    def _on_reset(self):
        """Handle reset button click."""
        if self.on_reset_callback:
            self.on_reset_callback()
