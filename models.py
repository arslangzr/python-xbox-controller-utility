"""Data models for the Xbox Controller Utility."""

from dataclasses import dataclass
from typing import Dict, Any, Optional
from datetime import datetime


@dataclass
class Theme:
    """Theme configuration for the application."""
    bg: str
    fg: str
    accent: str
    accent_hover: str
    success: str
    danger: str
    warning: str
    card_bg: str
    border: str
    input_bg: str
    text: str
    text_secondary: str
    button_text: str


class ThemePresets:
    """Predefined theme configurations."""
    
    @staticmethod
    def light() -> Theme:
        """Light theme colors."""
        return Theme(
            bg='#f5f6fa',
            fg='#2c3e50',
            accent='#3498db',
            accent_hover='#2980b9',
            success='#27ae60',
            danger='#e74c3c',
            warning='#f39c12',
            card_bg='#ffffff',
            border='#dcdde1',
            input_bg='#ffffff',
            text='#2c3e50',
            text_secondary='#7f8c8d',
            button_text='#ffffff'
        )
    
    @staticmethod
    def dark() -> Theme:
        """Dark theme colors."""
        return Theme(
            bg='#1e1e1e',
            fg='#e0e0e0',
            accent='#0d7377',
            accent_hover='#14ffec',
            success='#00d9a3',
            danger='#ff5252',
            warning='#ffc107',
            card_bg='#2d2d30',
            border='#3e3e42',
            input_bg='#252526',
            text='#e0e0e0',
            text_secondary='#969696',
            button_text='#ffffff'
        )


@dataclass
class ControllerInfo:
    """Information about a connected controller."""
    index: int
    name: str
    id: int
    guid: str
    num_axes: int
    num_buttons: int
    num_hats: int
    power_level: int


@dataclass
class SessionStatistics:
    """Statistics for the current session."""
    session_start: datetime
    button_presses: Dict[int, int]
    
    def elapsed_time(self) -> tuple[int, int, int]:
        """Returns (hours, minutes, seconds) elapsed."""
        elapsed = datetime.now() - self.session_start
        total_seconds = int(elapsed.total_seconds())
        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        return hours, minutes, seconds


@dataclass
class VibrationSettings:
    """Settings for controller vibration."""
    left_intensity: float = 1.0
    right_intensity: float = 1.0
    duration_ms: int = 1000
