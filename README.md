# Xbox Controller Utility Suite Pro

A comprehensive utility for managing Xbox controllers with support for vibration, input monitoring, and advanced features. This application is built following SOLID principles and clean architecture.

## Architecture Overview

The application has been refactored to follow **SOLID principles** for better maintainability, extensibility, and testability.

### SOLID Principles Implementation

#### 1. Single Responsibility Principle (SRP)
Each class has one clear, well-defined purpose:

- **`ControllerManager`**: Handles controller detection and lifecycle management
- **`VibrationController`**: Manages vibration patterns and control
- **`ThemeManager`**: Handles application theming
- **`InputMonitor`**: Monitors controller inputs in a separate thread
- **Tab classes**: Each tab is responsible for its own UI and logic

#### 2. Open/Closed Principle (OCP)
The system is open for extension but closed for modification:

- **Vibration Patterns**: New patterns can be added by creating new `VibrationPattern` subclasses without modifying existing code
- **Themes**: New themes can be added via `ThemePresets`
- **Tabs**: New tabs can be added by extending `BaseTab`

#### 3. Liskov Substitution Principle (LSP)
- All tab classes inherit from `BaseTab` and can be substituted for it
- All vibration patterns inherit from `VibrationPattern` base class

#### 4. Interface Segregation Principle (ISP)
- Managers provide focused, specific interfaces rather than monolithic ones
- Callbacks allow components to communicate without tight coupling

#### 5. Dependency Inversion Principle (DIP)
- `XboxControllerApp` depends on manager abstractions, not concrete implementations
- Dependencies are injected (managers are created and passed to the app)

## File Structure

```
python_code/
├── main.py                      # Entry point
├── app.py                       # Main application class (composition root)
├── models.py                    # Data models and structures
├── controller_manager.py        # Controller management
├── vibration_controller.py      # Vibration control and patterns
├── theme_manager.py             # Theme management
├── input_monitor.py             # Input monitoring
├── ui_components.py             # Reusable UI components
├── base_tab.py                  # Base class for tabs
└── tabs/
    ├── controller_info_tab.py   # Controller information tab
    ├── vibration_tab.py         # Vibration control tab
    ├── input_monitor_tab.py     # Input monitoring tab
    └── advanced_tab.py          # Advanced features tab
```

## Component Descriptions

### Core Components

#### `models.py`
- **Theme**: Dataclass for theme configuration
- **ThemePresets**: Light and dark theme definitions
- **ControllerInfo**: Controller information structure
- **SessionStatistics**: Session tracking data
- **VibrationSettings**: Vibration configuration

#### `controller_manager.py`
- Detects and manages connected controllers
- Provides controller information
- Handles controller lifecycle
- Uses pygame for low-level controller access

#### `vibration_controller.py`
- Controls controller vibration
- Implements pattern-based vibration (Strategy pattern)
- Extensible pattern system:
  - `PulsePattern`
  - `WavePattern`
  - `HeartbeatPattern`
  - `ThunderPattern`
  - `AlertPattern`

#### `theme_manager.py`
- Manages application themes
- Applies themes to TTK widgets
- Supports light and dark modes
- Notifies observers of theme changes

#### `input_monitor.py`
- Monitors controller inputs in background thread
- Reads axes, buttons, and D-Pad (hats)
- Provides callback-based updates
- Configurable update interval

### UI Components

#### `ui_components.py`
- **ModernButton**: Custom styled button with rounded corners
- **ToolTip**: Hover tooltip for widgets

#### `base_tab.py`
- Abstract base class for application tabs
- Enforces consistent tab interface
- Handles theme updates

#### Tab Classes
Each tab follows SRP and handles its own UI and interactions:
- **ControllerInfoTab**: Controller selection and information display
- **VibrationTab**: Vibration controls and patterns
- **InputMonitorTab**: Real-time input visualization
- **AdvancedTab**: Battery status, testing tools, and statistics

### Main Application

#### `app.py`
The composition root that:
- Creates and wires up all managers
- Sets up the main UI structure
- Handles menu and keyboard shortcuts
- Coordinates between components
- Manages application lifecycle

#### `main.py`
Simple entry point that instantiates the application.

## Features

- 🎮 **Controller Detection**: Automatic detection of connected Xbox controllers
- 📳 **Vibration Control**: 
  - Adjustable left/right motor intensity
  - Configurable duration
  - 5 preset vibration patterns
- 🎯 **Input Monitoring**: 
  - Real-time analog stick visualization
  - Trigger pressure display
  - Button press indicators
  - D-Pad state monitoring
- ⚙️ **Advanced Features**:
  - Battery level checking
  - Session statistics
  - Controller testing tools
  - Calibration information
- 🎨 **Theming**: 
  - Light and dark mode support
  - Consistent styling across all components
- ⌨️ **Keyboard Shortcuts**: Quick access to all features

## Keyboard Shortcuts

- **F5**: Refresh Controllers
- **Ctrl+1**: Controller Info Tab
- **Ctrl+2**: Vibration Tab
- **Ctrl+3**: Input Monitor Tab
- **Ctrl+4**: Advanced Tab
- **Space**: Toggle Vibration
- **Esc**: Stop Vibration
- **Alt+F4**: Exit Application

## Requirements

- Python 3.8+
- tkinter (usually included with Python)
- pygame

## Installation

```bash
pip install pygame
```

## Usage


## Virtual Environment & Dependencies

It is recommended to use a Python virtual environment (preferably named `.venv`) to manage dependencies and avoid conflicts with system packages.

### 1. Create a Virtual Environment

#### Windows (cmd or PowerShell)
```sh
python -m venv .venv
.venv\Scripts\activate
```

#### macOS/Linux (bash/zsh)
```sh
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Requirements

After activating the virtual environment, install dependencies:
```sh
pip install -r requirements.txt
```

### 3. Run the Application

```sh
python main.py
```

## Extending the Application

### Adding a New Vibration Pattern

Create a new class inheriting from `VibrationPattern` in [vibration_controller.py](vibration_controller.py):

```python
class CustomPattern(VibrationPattern):
    def execute(self, controller: pygame.joystick.Joystick) -> None:
        # Implement your custom pattern
        controller.rumble(0.5, 0.5, 500)
```

Register it in `VibrationController.__init__`:

```python
self._patterns['custom'] = CustomPattern()
```

### Adding a New Tab

Create a new tab class inheriting from `BaseTab`:

```python
from base_tab import BaseTab

class MyCustomTab(BaseTab):
    def _setup_ui(self):
        # Setup your UI
        pass
    
    def update_theme(self, theme: Theme):
        super().update_theme(theme)
        # Update theme-dependent elements
```

Add it to the notebook in [app.py](app.py):

```python
custom_frame = ttk.Frame(self.notebook)
self.notebook.add(custom_frame, text="🆕 Custom")
self.custom_tab = MyCustomTab(custom_frame)
```

### Adding a New Theme

Add a static method to `ThemePresets` in [models.py](models.py):

```python
@staticmethod
def custom() -> Theme:
    return Theme(
        bg='#color1',
        fg='#color2',
        # ... other colors
    )
```

## Design Patterns Used

- **Strategy Pattern**: Vibration patterns
- **Observer Pattern**: Callbacks for state changes
- **Template Method**: BaseTab abstract class
- **Dependency Injection**: Managers injected into app
- **Composition**: App composes managers and tabs
- **Factory**: Pattern creation in VibrationController

## Benefits of This Architecture

1. **Maintainability**: Each component has a clear, single purpose
2. **Testability**: Components can be tested in isolation
3. **Extensibility**: Easy to add new features without modifying existing code
4. **Reusability**: Components can be reused in other projects
5. **Scalability**: New features can be added without affecting existing ones
6. **Readability**: Clear separation of concerns makes code easier to understand

## License

MIT License - Feel free to use and modify as needed.
