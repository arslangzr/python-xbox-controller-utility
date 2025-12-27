"""Main application class following SOLID principles."""

import sys
import time
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from typing import Optional

# Import managers
from controller_manager import ControllerManager
from vibration_controller import VibrationController
from theme_manager import ThemeManager
from input_monitor import InputMonitor

# Import models
from models import SessionStatistics, VibrationSettings

# Import tabs
from tabs.controller_info_tab import ControllerInfoTab
from tabs.vibration_tab import VibrationTab
from tabs.input_monitor_tab import InputMonitorTab
from tabs.advanced_tab import AdvancedTab


class XboxControllerApp:
    """
    Main application class following Dependency Inversion Principle.
    Depends on abstractions (managers) rather than concrete implementations.
    """
    
    def __init__(self, root: tk.Tk):
        """
        Initialize the application.
        
        Args:
            root: Root Tk window.
        """
        self.root = root
        self.root.title("Xbox Controller Utility Suite Pro")
        self.root.geometry("950x750")
        self.root.minsize(900, 700)
        
        # Initialize managers (Dependency Injection)
        self.controller_manager = ControllerManager()
        self.vibration_controller = VibrationController()
        self.input_monitor = InputMonitor()
        
        # Setup TTK style and theme manager
        style = ttk.Style()
        self.theme_manager = ThemeManager(style)
        
        # Session statistics
        self.statistics = SessionStatistics(
            session_start=datetime.now(),
            button_presses={}
        )
        
        # UI references
        self.notebook: Optional[ttk.Notebook] = None
        self.status_label: Optional[ttk.Label] = None
        self.time_label: Optional[ttk.Label] = None
        self.controller_count_label: Optional[ttk.Label] = None
        
        # Tab instances
        self.info_tab: Optional[ControllerInfoTab] = None
        self.vibration_tab: Optional[VibrationTab] = None
        self.input_monitor_tab: Optional[InputMonitorTab] = None
        self.advanced_tab: Optional[AdvancedTab] = None
        
        # Setup callbacks
        self._setup_callbacks()
        
        # Setup UI
        self._setup_menu()
        self._setup_ui()
        self._setup_status_bar()
        self._setup_shortcuts()
        
        # Initialize
        self.theme_manager.apply_theme()
        self._apply_theme_to_tabs()
        self.detect_controllers()
        self.input_monitor.start()
        
        # Start periodic updates
        self._update_time()
        self._update_statistics()
        
        # Set window close handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def _setup_callbacks(self):
        """Setup callbacks for managers."""
        self.vibration_controller.set_state_change_callback(self._on_vibration_state_changed)
        self.input_monitor.set_input_update_callback(self._on_input_update)
        self.theme_manager.set_theme_change_callback(self._on_theme_changed)
    
    def _setup_menu(self):
        """Create menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Refresh Controllers", command=self.detect_controllers, accelerator="F5")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing, accelerator="Alt+F4")
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Toggle Dark Mode", command=self.toggle_theme)
        view_menu.add_separator()
        view_menu.add_command(label="Controller Info", command=lambda: self.notebook.select(0), accelerator="Ctrl+1")
        view_menu.add_command(label="Vibration", command=lambda: self.notebook.select(1), accelerator="Ctrl+2")
        view_menu.add_command(label="Input Monitor", command=lambda: self.notebook.select(2), accelerator="Ctrl+3")
        view_menu.add_command(label="Advanced", command=lambda: self.notebook.select(3), accelerator="Ctrl+4")
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Test All Buttons", command=self._test_all_buttons)
        tools_menu.add_command(label="Check Battery", command=self._check_battery)
        tools_menu.add_command(label="Calibration Info", command=self._show_calibration)
        tools_menu.add_command(label="Reset Controller", command=self._reset_controller)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self._show_about)
        help_menu.add_command(label="Keyboard Shortcuts", command=self._show_shortcuts)
    
    def _setup_ui(self):
        """Setup the main UI."""
        # Main container
        main_container = ttk.Frame(self.root, padding="10")
        main_container.pack(fill='both', expand=True)
        
        # Title section
        title_frame = ttk.Frame(main_container)
        title_frame.pack(fill='x', pady=(0, 10))
        
        title_label = ttk.Label(title_frame, text="🎮 Xbox Controller Utility Suite", style='Title.TLabel')
        title_label.pack(side='left')
        
        self.controller_count_label = ttk.Label(title_frame, text="0 Controllers", style='Info.TLabel')
        self.controller_count_label.pack(side='right', padx=10)
        
        # Create notebook
        self.notebook = ttk.Notebook(main_container)
        self.notebook.pack(fill='both', expand=True)
        
        # Create tabs
        self._create_tabs()
    
    def _create_tabs(self):
        """Create all application tabs."""
        # Controller Info Tab
        info_frame = ttk.Frame(self.notebook)
        self.notebook.add(info_frame, text="📋 Controllers")
        self.info_tab = ControllerInfoTab(info_frame)
        self.info_tab.set_controller_select_callback(self._on_controller_selected)
        self.info_tab.set_refresh_callback(self.detect_controllers)
        
        # Vibration Tab
        vibration_frame = ttk.Frame(self.notebook)
        self.notebook.add(vibration_frame, text="📳 Vibration")
        self.vibration_tab = VibrationTab(vibration_frame)
        self.vibration_tab.set_start_callback(self._start_vibration)
        self.vibration_tab.set_stop_callback(self._stop_vibration)
        self.vibration_tab.set_pattern_callback(self._play_pattern)
        
        # Input Monitor Tab
        input_frame = ttk.Frame(self.notebook)
        self.notebook.add(input_frame, text="🎯 Input Monitor")
        self.input_monitor_tab = InputMonitorTab(input_frame)
        
        # Advanced Tab
        advanced_frame = ttk.Frame(self.notebook)
        self.notebook.add(advanced_frame, text="⚙️ Advanced")
        self.advanced_tab = AdvancedTab(advanced_frame)
        self.advanced_tab.set_check_battery_callback(self._check_battery)
        self.advanced_tab.set_test_buttons_callback(self._test_all_buttons)
        self.advanced_tab.set_calibration_callback(self._show_calibration)
        self.advanced_tab.set_reset_callback(self._reset_controller)
    
    def _setup_status_bar(self):
        """Create status bar."""
        status_bar = ttk.Frame(self.root, relief='sunken', padding="2")
        status_bar.pack(side='bottom', fill='x')
        
        self.status_label = ttk.Label(status_bar, text="Ready", style='Info.TLabel')
        self.status_label.pack(side='left', padx=5)
        
        self.time_label = ttk.Label(status_bar, text="", style='Info.TLabel')
        self.time_label.pack(side='right', padx=5)
    
    def _setup_shortcuts(self):
        """Setup keyboard shortcuts."""
        self.root.bind('<F5>', lambda e: self.detect_controllers())
        self.root.bind('<Control-Key-1>', lambda e: self.notebook.select(0))
        self.root.bind('<Control-Key-2>', lambda e: self.notebook.select(1))
        self.root.bind('<Control-Key-3>', lambda e: self.notebook.select(2))
        self.root.bind('<Control-Key-4>', lambda e: self.notebook.select(3))
        self.root.bind('<space>', lambda e: self._toggle_vibration())
        self.root.bind('<Escape>', lambda e: self._stop_vibration())
    
    def detect_controllers(self):
        """Detect connected controllers."""
        count = self.controller_manager.detect_controllers()
        
        # Update UI
        self.controller_count_label.config(text=f"{count} Controller{'s' if count != 1 else ''}")
        
        # Update controller list
        controller_names = [
            self.controller_manager.get_controller_name(i)
            for i in range(count)
        ]
        self.info_tab.update_controller_list(controller_names)
        
        # Auto-select first controller
        if count > 0:
            self.info_tab.select_controller(0)
            self._on_controller_selected(0)
            self.update_status(f"Found {count} controller(s)")
        else:
            self.update_status("No controllers found", 5000)
    
    def _on_controller_selected(self, index: int):
        """Handle controller selection."""
        controller = self.controller_manager.get_controller(index)
        if not controller:
            return
        
        # Update info tab
        info = self.controller_manager.get_controller_info(index)
        self.info_tab.display_controller_info(info)
        
        # Set controller for other managers
        self.vibration_controller.set_controller(controller)
        self.input_monitor.set_controller(controller)
        
        self.update_status(f"Selected: {controller.get_name()}")
    
    def _start_vibration(self):
        """Start vibration."""
        settings = self.vibration_tab.get_settings()
        success = self.vibration_controller.start(settings)
        
        if not success:
            messagebox.showwarning("No Controller", "Please select a controller first")
            return
        
        left_pct = int(settings.left_intensity * 100)
        right_pct = int(settings.right_intensity * 100)
        self.update_status(f"Vibration started: L={left_pct}% R={right_pct}%")
    
    def _stop_vibration(self):
        """Stop vibration."""
        self.vibration_controller.stop()
        self.update_status("Vibration stopped")
    
    def _toggle_vibration(self):
        """Toggle vibration on/off."""
        if self.vibration_controller.is_vibrating():
            self._stop_vibration()
        else:
            self._start_vibration()
    
    def _play_pattern(self, pattern_name: str):
        """Play a vibration pattern."""
        success = self.vibration_controller.play_pattern(pattern_name)
        if success:
            self.update_status(f"Playing pattern: {pattern_name.title()}")
        else:
            messagebox.showwarning("No Controller", "Please select a controller first")
    
    def _on_vibration_state_changed(self, is_vibrating: bool):
        """Handle vibration state change."""
        self.vibration_tab.update_status(is_vibrating)
    
    def _on_input_update(self, input_data: dict):
        """Handle input updates from monitor."""
        # Only update if on input monitor tab
        if self.notebook.index(self.notebook.select()) == 2:
            self.input_monitor_tab.update_inputs(input_data)
    
    def _check_battery(self):
        """Check controller battery."""
        controller = self.vibration_controller._current_controller
        if not controller:
            messagebox.showwarning("No Controller", "Please select a controller first")
            return
        
        try:
            power_level = controller.get_power_level()
            self.advanced_tab.update_battery_display(power_level)
            self.update_status("Battery check complete")
        except Exception as e:
            self.update_status("Battery info unavailable", 5000)
    
    def _test_all_buttons(self):
        """Test all buttons."""
        messagebox.showinfo(
            "Button Test",
            "Press each button on your controller.\nWatch the Input Monitor tab for real-time feedback.\n\nPress OK to continue..."
        )
        self.notebook.select(2)
    
    def _show_calibration(self):
        """Show calibration info."""
        controller = self.vibration_controller._current_controller
        if not controller:
            messagebox.showwarning("No Controller", "Please select a controller first")
            return
        
        info = f"Controller: {controller.get_name()}\n\n"
        info += "═══════════════════════════════\n\n"
        info += "📍 CALIBRATION INSTRUCTIONS:\n\n"
        info += "1. Move all sticks through their full range\n"
        info += "2. Press all triggers fully\n"
        info += "3. Test all buttons\n"
        info += "4. Check D-Pad in all directions\n\n"
        info += "═══════════════════════════════\n\n"
        info += f"Axes detected: {controller.get_numaxes()}\n"
        info += f"Buttons detected: {controller.get_numbuttons()}\n"
        info += f"Hats detected: {controller.get_numhats()}"
        
        messagebox.showinfo("Calibration Info", info)
    
    def _reset_controller(self):
        """Reset controller."""
        self.vibration_controller.stop()
        messagebox.showinfo("Reset Complete", "✅ Controller vibration stopped and reset successfully.")
        self.update_status("Controller reset")
    
    def _show_about(self):
        """Show about dialog."""
        about_text = "Xbox Controller Utility Suite Pro\n\n"
        about_text += "Version 2.0\n\n"
        about_text += "A comprehensive utility for managing Xbox controllers\n"
        about_text += "with support for vibration, input monitoring, and more.\n\n"
        about_text += "Built with Python, Tkinter, and Pygame\n"
        about_text += "Following SOLID principles and clean architecture"
        
        messagebox.showinfo("About", about_text)
    
    def _show_shortcuts(self):
        """Show keyboard shortcuts."""
        shortcuts = "Keyboard Shortcuts:\n\n"
        shortcuts += "F5 - Refresh Controllers\n"
        shortcuts += "Ctrl+1 - Controller Info Tab\n"
        shortcuts += "Ctrl+2 - Vibration Tab\n"
        shortcuts += "Ctrl+3 - Input Monitor Tab\n"
        shortcuts += "Ctrl+4 - Advanced Tab\n"
        shortcuts += "Space - Toggle Vibration\n"
        shortcuts += "Esc - Stop Vibration\n"
        shortcuts += "Alt+F4 - Exit Application"
        
        messagebox.showinfo("Keyboard Shortcuts", shortcuts)
    
    def toggle_theme(self):
        """Toggle between light and dark themes."""
        theme = self.theme_manager.toggle_theme()
        
        mode_name = "🌙 Dark mode" if self.theme_manager.is_dark_mode() else "☀️ Light mode"
        self.update_status(f"{mode_name} enabled")
    
    def _on_theme_changed(self, theme):
        """Handle theme change."""
        # Apply theme to root window
        self.root.configure(bg=theme.bg)
        
        # Apply theme to tabs
        self._apply_theme_to_tabs()
    
    def _apply_theme_to_tabs(self):
        """Apply current theme to all tabs."""
        theme = self.theme_manager.get_current_theme()
        
        if self.info_tab:
            self.info_tab.update_theme(theme)
        if self.vibration_tab:
            self.vibration_tab.update_theme(theme)
        if self.input_monitor_tab:
            self.input_monitor_tab.update_theme(theme)
        if self.advanced_tab:
            self.advanced_tab.update_theme(theme)
    
    def _update_time(self):
        """Update status bar time."""
        current_time = time.strftime("%I:%M:%S %p")
        if self.time_label:
            self.time_label.config(text=current_time)
        self.root.after(1000, self._update_time)
    
    def _update_statistics(self):
        """Update statistics display."""
        controller = self.vibration_controller._current_controller
        if controller and self.advanced_tab:
            self.advanced_tab.update_statistics(
                controller_name=controller.get_name(),
                num_axes=controller.get_numaxes(),
                num_buttons=controller.get_numbuttons(),
                num_hats=controller.get_numhats(),
                is_monitoring=self.input_monitor.is_monitoring(),
                is_vibrating=self.vibration_controller.is_vibrating(),
                stats=self.statistics
            )
        
        self.root.after(1000, self._update_statistics)
    
    def update_status(self, message: str, duration: int = 3000):
        """
        Update status bar message.
        
        Args:
            message: Status message to display.
            duration: Duration in milliseconds (0 for permanent).
        """
        if self.status_label:
            self.status_label.config(text=message)
            if duration:
                self.root.after(duration, lambda: self.status_label.config(text="Ready"))
    
    def on_closing(self):
        """Handle window closing."""
        if messagebox.askokcancel("Quit", "Are you sure you want to exit?"):
            self.cleanup()
            self.root.destroy()
    
    def cleanup(self):
        """Clean up resources."""
        self.input_monitor.stop()
        self.vibration_controller.stop()
        self.controller_manager.cleanup()
    
    def run(self):
        """Start the application main loop."""
        self.root.mainloop()
