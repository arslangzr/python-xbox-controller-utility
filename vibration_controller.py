"""Vibration control following Single Responsibility Principle."""

import time
import threading
from typing import Optional, Callable
import pygame
from models import VibrationSettings


class VibrationPattern:
    """Base class for vibration patterns (Open/Closed Principle)."""
    
    def execute(self, controller: pygame.joystick.Joystick) -> None:
        """Execute the vibration pattern."""
        raise NotImplementedError


class PulsePattern(VibrationPattern):
    """Three strong pulses pattern."""
    
    def execute(self, controller: pygame.joystick.Joystick) -> None:
        for _ in range(3):
            controller.rumble(1.0, 1.0, 300)
            time.sleep(0.5)


class WavePattern(VibrationPattern):
    """Alternating left-right pattern."""
    
    def execute(self, controller: pygame.joystick.Joystick) -> None:
        for _ in range(2):
            controller.rumble(1.0, 0.0, 300)
            time.sleep(0.3)
            controller.rumble(0.0, 1.0, 300)
            time.sleep(0.3)


class HeartbeatPattern(VibrationPattern):
    """Realistic heartbeat pattern."""
    
    def execute(self, controller: pygame.joystick.Joystick) -> None:
        for _ in range(3):
            controller.rumble(0.8, 0.8, 150)
            time.sleep(0.2)
            controller.rumble(1.0, 1.0, 150)
            time.sleep(0.6)


class ThunderPattern(VibrationPattern):
    """Random intensity bursts."""
    
    def execute(self, controller: pygame.joystick.Joystick) -> None:
        import random
        for _ in range(5):
            intensity = random.uniform(0.5, 1.0)
            controller.rumble(intensity, intensity, 200)
            time.sleep(random.uniform(0.1, 0.4))


class AlertPattern(VibrationPattern):
    """Quick attention-grabbing pattern."""
    
    def execute(self, controller: pygame.joystick.Joystick) -> None:
        for _ in range(5):
            controller.rumble(0.7, 0.7, 100)
            time.sleep(0.15)


class VibrationController:
    """Controls controller vibration following SRP."""
    
    def __init__(self):
        """Initialize the vibration controller."""
        self._is_vibrating = False
        self._current_controller: Optional[pygame.joystick.Joystick] = None
        self._on_state_change: Optional[Callable[[bool], None]] = None
        
        # Register patterns (Open/Closed Principle)
        self._patterns = {
            'pulse': PulsePattern(),
            'wave': WavePattern(),
            'heartbeat': HeartbeatPattern(),
            'thunder': ThunderPattern(),
            'alert': AlertPattern()
        }
    
    def set_controller(self, controller: Optional[pygame.joystick.Joystick]):
        """Set the active controller."""
        self._current_controller = controller
    
    def start(self, settings: VibrationSettings) -> bool:
        """
        Start vibration with given settings.
        
        Args:
            settings: Vibration settings.
            
        Returns:
            True if started successfully, False otherwise.
        """
        if not self._current_controller:
            return False
        
        self._current_controller.rumble(
            settings.left_intensity,
            settings.right_intensity,
            settings.duration_ms
        )
        self._is_vibrating = True
        
        if self._on_state_change:
            self._on_state_change(True)
        
        return True
    
    def stop(self):
        """Stop vibration."""
        if self._current_controller:
            self._current_controller.stop_rumble()
        
        self._is_vibrating = False
        
        if self._on_state_change:
            self._on_state_change(False)
    
    def is_vibrating(self) -> bool:
        """Check if currently vibrating."""
        return self._is_vibrating
    
    def play_pattern(self, pattern_name: str) -> bool:
        """
        Play a predefined vibration pattern.
        
        Args:
            pattern_name: Name of the pattern to play.
            
        Returns:
            True if pattern started, False otherwise.
        """
        if not self._current_controller or pattern_name not in self._patterns:
            return False
        
        def pattern_thread():
            pattern = self._patterns[pattern_name]
            pattern.execute(self._current_controller)
            self.stop()
        
        thread = threading.Thread(target=pattern_thread, daemon=True)
        thread.start()
        return True
    
    def get_available_patterns(self) -> list[str]:
        """Get list of available pattern names."""
        return list(self._patterns.keys())
    
    def set_state_change_callback(self, callback: Callable[[bool], None]):
        """Set callback to be called when vibration state changes."""
        self._on_state_change = callback
