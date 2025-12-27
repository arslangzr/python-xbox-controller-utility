"""Theme management following Single Responsibility Principle."""

from typing import Callable, Optional
from tkinter import ttk
from models import Theme, ThemePresets


class ThemeManager:
    """Manages application theming."""
    
    def __init__(self, style: ttk.Style):
        """
        Initialize the theme manager.
        
        Args:
            style: TTK Style object to configure.
        """
        self._style = style
        self._current_theme = ThemePresets.light()
        self._is_dark_mode = False
        self._on_theme_change: Optional[Callable[[Theme], None]] = None
        
        # Configure base style
        self._style.theme_use('clam')
    
    def get_current_theme(self) -> Theme:
        """Get the current theme."""
        return self._current_theme
    
    def is_dark_mode(self) -> bool:
        """Check if dark mode is enabled."""
        return self._is_dark_mode
    
    def toggle_theme(self) -> Theme:
        """
        Toggle between light and dark themes.
        
        Returns:
            The new current theme.
        """
        self._is_dark_mode = not self._is_dark_mode
        self._current_theme = ThemePresets.dark() if self._is_dark_mode else ThemePresets.light()
        
        self.apply_theme()
        
        if self._on_theme_change:
            self._on_theme_change(self._current_theme)
        
        return self._current_theme
    
    def apply_theme(self):
        """Apply the current theme to TTK widgets."""
        theme = self._current_theme
        
        # Configure ttk styles
        self._style.configure('TFrame', background=theme.bg)
        self._style.configure('TLabel', background=theme.bg, foreground=theme.text)
        self._style.configure('TLabelframe', background=theme.bg, 
                           bordercolor=theme.border, relief='flat')
        self._style.configure('TLabelframe.Label', background=theme.bg, 
                           foreground=theme.text, font=('Arial', 10, 'bold'))
        
        # Button styles
        self._style.configure('TButton', background=theme.accent, 
                           foreground=theme.button_text, borderwidth=0, 
                           focuscolor='none', font=('Arial', 10))
        self._style.map('TButton', background=[('active', theme.accent_hover)])
        
        self._style.configure('Primary.TButton', background=theme.accent, 
                           foreground=theme.button_text, font=('Arial', 10, 'bold'))
        self._style.configure('Danger.TButton', background=theme.danger, 
                           foreground=theme.button_text)
        self._style.configure('Success.TButton', background=theme.success, 
                           foreground=theme.button_text)
        
        # Entry and text styles
        self._style.configure('TEntry', fieldbackground=theme.input_bg, 
                           foreground=theme.text, bordercolor=theme.border)
        
        # Title labels
        self._style.configure('Title.TLabel', background=theme.bg, 
                           foreground=theme.text, font=('Arial', 18, 'bold'))
        self._style.configure('Subtitle.TLabel', background=theme.bg, 
                           foreground=theme.text, font=('Arial', 11, 'bold'))
        self._style.configure('Info.TLabel', background=theme.bg, 
                           foreground=theme.text_secondary, font=('Arial', 10))
        
        # Notebook
        self._style.configure('TNotebook', background=theme.bg, borderwidth=0)
        self._style.configure('TNotebook.Tab', background=theme.card_bg, 
                           foreground=theme.text, padding=[20, 10],
                           font=('Arial', 10, 'bold'))
        self._style.map('TNotebook.Tab', background=[('selected', theme.accent)],
                      foreground=[('selected', theme.button_text)])
        
        # Progressbar
        self._style.configure('TProgressbar', background=theme.accent, 
                           troughcolor=theme.border, borderwidth=0, thickness=20)
    
    def set_theme_change_callback(self, callback: Callable[[Theme], None]):
        """Set callback to be called when theme changes."""
        self._on_theme_change = callback
