"""Input monitoring following Single Responsibility Principle."""

import time
import threading
from typing import Optional, Callable, Dict, Any
import pygame


class InputMonitor:
    """Monitors controller inputs in a separate thread."""
    
    def __init__(self, update_interval: float = 0.03):
        """
        Initialize the input monitor.
        
        Args:
            update_interval: Time between updates in seconds.
        """
        self._controller: Optional[pygame.joystick.Joystick] = None
        self._monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._update_interval = update_interval
        self._on_input_update: Optional[Callable[[Dict[str, Any]], None]] = None
    
    def set_controller(self, controller: Optional[pygame.joystick.Joystick]):
        """Set the controller to monitor."""
        self._controller = controller
    
    def start(self):
        """Start monitoring inputs."""
        if self._monitoring:
            return
        
        self._monitoring = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
    
    def stop(self):
        """Stop monitoring inputs."""
        self._monitoring = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=1)
            self._monitor_thread = None
    
    def is_monitoring(self) -> bool:
        """Check if monitoring is active."""
        return self._monitoring
    
    def set_input_update_callback(self, callback: Callable[[Dict[str, Any]], None]):
        """Set callback to be called with input updates."""
        self._on_input_update = callback
    
    def _monitor_loop(self):
        """Main monitoring loop."""
        while self._monitoring:
            pygame.event.pump()
            
            if self._controller and self._on_input_update:
                input_data = self._read_inputs()
                self._on_input_update(input_data)
            
            time.sleep(self._update_interval)
    
    def _read_inputs(self) -> Dict[str, Any]:
        """
        Read all inputs from the controller.
        
        Returns:
            Dictionary containing axes, buttons, and hats data.
        """
        if not self._controller:
            return {}
        
        # Read axes
        axes = []
        for i in range(self._controller.get_numaxes()):
            axes.append(self._controller.get_axis(i))
        
        # Read buttons
        buttons = []
        for i in range(self._controller.get_numbuttons()):
            buttons.append(self._controller.get_button(i))
        
        # Read hats (D-Pad)
        hats = []
        for i in range(self._controller.get_numhats()):
            hats.append(self._controller.get_hat(i))
        
        return {
            'axes': axes,
            'buttons': buttons,
            'hats': hats
        }
