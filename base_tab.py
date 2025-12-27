"""Base class for tab views following Interface Segregation Principle."""

import tkinter as tk
from tkinter import ttk
from abc import ABC, abstractmethod
from models import Theme


class BaseTab(ABC):
    """Abstract base class for application tabs."""
    
    def __init__(self, parent: ttk.Frame):
        """
        Initialize the base tab.
        
        Args:
            parent: Parent frame for this tab.
        """
        self.parent = parent
        self.theme: Theme = None
        self._setup_ui()
    
    @abstractmethod
    def _setup_ui(self):
        """Setup the UI for this tab. Must be implemented by subclasses."""
        pass
    
    @abstractmethod
    def update_theme(self, theme: Theme):
        """
        Update the tab's theme.
        
        Args:
            theme: New theme to apply.
        """
        self.theme = theme
    
    def get_frame(self) -> ttk.Frame:
        """
        Get the tab's frame.
        
        Returns:
            The parent frame.
        """
        return self.parent
