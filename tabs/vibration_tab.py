"""Vibration control tab."""

import tkinter as tk
from tkinter import ttk
from base_tab import BaseTab
from models import Theme, VibrationSettings
from ui_components import ToolTip


class VibrationTab(BaseTab):
    """Tab for controlling vibration."""
    
    def __init__(self, parent: ttk.Frame):
        """Initialize the vibration tab."""
        self.left_intensity = tk.DoubleVar(value=1.0)
        self.right_intensity = tk.DoubleVar(value=1.0)
        self.vibration_duration = tk.IntVar(value=1000)
        
        self.vib_status_label = None
        self.vib_indicator = None
        self.vib_indicator_circle = None
        self.left_value_label = None
        self.right_value_label = None
        self.left_progress = None
        self.right_progress = None
        
        self.on_start_callback = None
        self.on_stop_callback = None
        self.on_pattern_callback = None
        
        super().__init__(parent)
    
    def _setup_ui(self):
        """Setup the UI for the vibration tab."""
        main_container = ttk.Frame(self.parent)
        main_container.pack(expand=True, fill='both', padx=20, pady=20)
        
        # Status display
        status_frame = ttk.LabelFrame(main_container, text="📳 Vibration Status", padding=15)
        status_frame.pack(fill='x', pady=(0, 15))
        
        status_inner = ttk.Frame(status_frame)
        status_inner.pack()
        
        self.vib_status_label = ttk.Label(
            status_inner,
            text="● OFF",
            font=("Arial", 18, "bold"),
            foreground='#7f8c8d'
        )
        self.vib_status_label.pack()
        
        self.vib_indicator = tk.Canvas(
            status_inner,
            width=20,
            height=20,
            highlightthickness=0,
            bg='#f0f0f0'
        )
        self.vib_indicator.pack(pady=5)
        self.vib_indicator_circle = self.vib_indicator.create_oval(2, 2, 18, 18, fill='#95a5a6', outline='')
        
        # Intensity controls
        controls_frame = ttk.LabelFrame(main_container, text="🎚️ Motor Intensity Controls", padding=15)
        controls_frame.pack(fill='x', pady=(0, 15))
        
        # Left motor
        self._setup_motor_control(
            controls_frame,
            "◀ Left Motor:",
            self.left_intensity,
            'left'
        )
        
        # Right motor
        self._setup_motor_control(
            controls_frame,
            "▶ Right Motor:",
            self.right_intensity,
            'right'
        )
        
        # Duration control
        duration_frame = ttk.Frame(controls_frame)
        duration_frame.pack(fill='x', pady=(10, 0))
        
        ttk.Label(duration_frame, text="⏱️ Duration:", style='Subtitle.TLabel').pack(side='left', padx=(0, 10))
        duration_spinbox = ttk.Spinbox(
            duration_frame,
            from_=100,
            to=10000,
            increment=100,
            textvariable=self.vibration_duration,
            width=12,
            font=('Arial', 10)
        )
        duration_spinbox.pack(side='left')
        ttk.Label(duration_frame, text="ms", style='Info.TLabel').pack(side='left', padx=(5, 0))
        
        # Control buttons
        button_frame = ttk.LabelFrame(main_container, text="🎛️ Controls", padding=15)
        button_frame.pack(fill='x', pady=(0, 15))
        
        btn_container = ttk.Frame(button_frame)
        btn_container.pack()
        
        start_btn = ttk.Button(
            btn_container,
            text="▶ Start (Space)",
            command=self._on_start,
            width=15,
            style='Success.TButton'
        )
        start_btn.pack(side='left', padx=5)
        ToolTip(start_btn, "Start vibration with current settings")
        
        stop_btn = ttk.Button(
            btn_container,
            text="⏹ Stop (Esc)",
            command=self._on_stop,
            width=15,
            style='Danger.TButton'
        )
        stop_btn.pack(side='left', padx=5)
        ToolTip(stop_btn, "Stop all vibration")
        
        # Preset patterns
        pattern_frame = ttk.LabelFrame(main_container, text="🎵 Vibration Patterns", padding=15)
        pattern_frame.pack(fill='x')
        
        pattern_container = ttk.Frame(pattern_frame)
        pattern_container.pack()
        
        patterns = [
            ("💓 Pulse", 'pulse', "Three strong pulses"),
            ("🌊 Wave", 'wave', "Alternating left-right pattern"),
            ("❤️ Heartbeat", 'heartbeat', "Realistic heartbeat pattern"),
            ("⚡ Thunder", 'thunder', "Random intensity bursts"),
            ("🔔 Alert", 'alert', "Quick attention-grabbing pattern")
        ]
        
        for text, pattern, tooltip in patterns:
            btn = ttk.Button(
                pattern_container,
                text=text,
                width=15,
                command=lambda p=pattern: self._on_pattern(p)
            )
            btn.pack(side='left', padx=3)
            ToolTip(btn, tooltip)
    
    def _setup_motor_control(self, parent, label_text, variable, motor_type):
        """Setup motor intensity control."""
        motor_frame = ttk.Frame(parent)
        motor_frame.pack(fill='x', pady=5)
        
        ttk.Label(motor_frame, text=label_text, style='Subtitle.TLabel').pack(anchor='w')
        
        control = ttk.Frame(motor_frame)
        control.pack(fill='x', pady=5)
        
        scale = ttk.Scale(
            control,
            from_=0,
            to=1,
            orient='horizontal',
            variable=variable,
            length=400
        )
        scale.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        value_label = ttk.Label(
            control,
            text="100%",
            width=6,
            style='Info.TLabel',
            font=('Arial', 11, 'bold')
        )
        value_label.pack(side='right')
        scale.config(command=lambda v: self._update_motor_display(motor_type, v, value_label))
        
        progress = ttk.Progressbar(motor_frame, length=400, mode='determinate')
        progress.pack(fill='x')
        progress['value'] = 100
        
        # Store references
        if motor_type == 'left':
            self.left_value_label = value_label
            self.left_progress = progress
        else:
            self.right_value_label = value_label
            self.right_progress = progress
    
    def _update_motor_display(self, motor, value, label):
        """Update motor intensity display."""
        percentage = int(float(value) * 100)
        label.config(text=f"{percentage}%")
        
        if motor == 'left' and self.left_progress:
            self.left_progress['value'] = percentage
        elif motor == 'right' and self.right_progress:
            self.right_progress['value'] = percentage
    
    def update_theme(self, theme: Theme):
        """Update the tab's theme."""
        super().update_theme(theme)
        
        if self.vib_indicator:
            self.vib_indicator.configure(bg=theme.bg)
    
    def set_start_callback(self, callback):
        """Set callback for start button."""
        self.on_start_callback = callback
    
    def set_stop_callback(self, callback):
        """Set callback for stop button."""
        self.on_stop_callback = callback
    
    def set_pattern_callback(self, callback):
        """Set callback for pattern buttons."""
        self.on_pattern_callback = callback
    
    def get_settings(self) -> VibrationSettings:
        """Get current vibration settings."""
        return VibrationSettings(
            left_intensity=self.left_intensity.get(),
            right_intensity=self.right_intensity.get(),
            duration_ms=self.vibration_duration.get()
        )
    
    def update_status(self, is_vibrating: bool):
        """Update vibration status display."""
        if is_vibrating:
            self.vib_status_label.config(text="● ON", foreground='#27ae60')
            self.vib_indicator.itemconfig(self.vib_indicator_circle, fill='#27ae60')
        else:
            self.vib_status_label.config(text="● OFF", foreground='#7f8c8d')
            self.vib_indicator.itemconfig(self.vib_indicator_circle, fill='#95a5a6')
    
    def _on_start(self):
        """Handle start button click."""
        if self.on_start_callback:
            self.on_start_callback()
    
    def _on_stop(self):
        """Handle stop button click."""
        if self.on_stop_callback:
            self.on_stop_callback()
    
    def _on_pattern(self, pattern_name):
        """Handle pattern button click."""
        if self.on_pattern_callback:
            self.on_pattern_callback(pattern_name)
