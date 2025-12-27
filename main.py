"""
Xbox Controller Utility Suite Pro
Entry point for the application.

This application follows SOLID principles:
- Single Responsibility: Each class has one clear purpose
- Open/Closed: Easy to extend with new patterns, tabs, or features
- Liskov Substitution: Tab classes can be substituted via BaseTab
- Interface Segregation: Managers provide focused interfaces
- Dependency Inversion: App depends on manager abstractions
"""

import tkinter as tk
from app import XboxControllerApp


def main():
    """Main entry point for the application."""
    root = tk.Tk()
    app = XboxControllerApp(root)
    app.run()


if __name__ == "__main__":
    main()

