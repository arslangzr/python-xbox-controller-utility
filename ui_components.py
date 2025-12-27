"""Reusable UI components."""

import tkinter as tk
from typing import Callable


class ModernButton(tk.Canvas):
    """Modern styled button with rounded corners."""
    
    def __init__(
        self,
        parent,
        text: str,
        command: Callable,
        color: str = "#3498db",
        hover_color: str = "#2980b9",
        **kwargs
    ):
        """
        Initialize a modern button.
        
        Args:
            parent: Parent widget.
            text: Button text.
            command: Function to call when clicked.
            color: Normal background color.
            hover_color: Background color on hover.
            **kwargs: Additional canvas parameters.
        """
        super().__init__(parent, highlightthickness=0, **kwargs)
        self.color = color
        self.hover_color = hover_color
        self.command = command
        self.text = text
        
        self.bind("<Button-1>", lambda e: command())
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        
        self.draw()
    
    def draw(self, is_hover: bool = False):
        """Draw the button."""
        self.delete("all")
        color = self.hover_color if is_hover else self.color
        
        # Rounded rectangle
        self.create_rounded_rectangle(
            2, 2,
            self.winfo_reqwidth() - 2,
            self.winfo_reqheight() - 2,
            radius=8,
            fill=color,
            outline=""
        )
        self.create_text(
            self.winfo_reqwidth() // 2,
            self.winfo_reqheight() // 2,
            text=self.text,
            fill="white",
            font=("Arial", 10, "bold")
        )
    
    def create_rounded_rectangle(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        radius: int = 25,
        **kwargs
    ):
        """Create a rounded rectangle."""
        points = [
            x1 + radius, y1,
            x1 + radius, y1,
            x2 - radius, y1,
            x2 - radius, y1,
            x2, y1,
            x2, y1 + radius,
            x2, y1 + radius,
            x2, y2 - radius,
            x2, y2 - radius,
            x2, y2,
            x2 - radius, y2,
            x2 - radius, y2,
            x1 + radius, y2,
            x1 + radius, y2,
            x1, y2,
            x1, y2 - radius,
            x1, y2 - radius,
            x1, y1 + radius,
            x1, y1 + radius,
            x1, y1
        ]
        return self.create_polygon(points, smooth=True, **kwargs)
    
    def on_enter(self, event):
        """Handle mouse enter."""
        self.draw(is_hover=True)
        self.config(cursor="hand2")
    
    def on_leave(self, event):
        """Handle mouse leave."""
        self.draw(is_hover=False)
        self.config(cursor="")


class ToolTip:
    """Create a tooltip for a given widget."""
    
    def __init__(self, widget, text: str):
        """
        Initialize a tooltip.
        
        Args:
            widget: Widget to attach tooltip to.
            text: Tooltip text.
        """
        self.widget = widget
        self.text = text
        self.tooltip = None
        self.widget.bind("<Enter>", self.show_tooltip)
        self.widget.bind("<Leave>", self.hide_tooltip)
    
    def show_tooltip(self, event=None):
        """Show the tooltip."""
        try:
            x, y, _, _ = self.widget.bbox("insert")
        except:
            x, y = 0, 0
        
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25
        
        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        
        label = tk.Label(
            self.tooltip,
            text=self.text,
            background="#2c3e50",
            foreground="white",
            relief="flat",
            borderwidth=0,
            font=("Arial", 9),
            padx=10,
            pady=5
        )
        label.pack()
    
    def hide_tooltip(self, event=None):
        """Hide the tooltip."""
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None
