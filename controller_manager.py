"""Controller management following Single Responsibility Principle."""

from typing import List, Optional, Callable
import pygame
from models import ControllerInfo


class ControllerManager:
    """Manages controller detection and lifecycle."""
    
    def __init__(self):
        """Initialize the controller manager."""
        pygame.init()
        pygame.joystick.init()
        self._controllers: List[pygame.joystick.Joystick] = []
        self._on_controller_change: Optional[Callable[[int], None]] = None
    
    def detect_controllers(self) -> int:
        """
        Detect all connected controllers.
        
        Returns:
            Number of controllers found.
        """
        pygame.joystick.quit()
        pygame.joystick.init()
        
        self._controllers.clear()
        count = pygame.joystick.get_count()
        
        for i in range(count):
            controller = pygame.joystick.Joystick(i)
            controller.init()
            self._controllers.append(controller)
        
        if self._on_controller_change:
            self._on_controller_change(count)
        
        return count
    
    def get_controller_count(self) -> int:
        """Get the number of connected controllers."""
        return len(self._controllers)
    
    def get_controller(self, index: int) -> Optional[pygame.joystick.Joystick]:
        """
        Get controller at specified index.
        
        Args:
            index: Controller index.
            
        Returns:
            Controller object or None if index is invalid.
        """
        if 0 <= index < len(self._controllers):
            return self._controllers[index]
        return None
    
    def get_all_controllers(self) -> List[pygame.joystick.Joystick]:
        """Get all connected controllers."""
        return self._controllers.copy()
    
    def get_controller_info(self, index: int) -> Optional[ControllerInfo]:
        """
        Get detailed information about a controller.
        
        Args:
            index: Controller index.
            
        Returns:
            ControllerInfo object or None if index is invalid.
        """
        controller = self.get_controller(index)
        if not controller:
            return None
        
        return ControllerInfo(
            index=index,
            name=controller.get_name(),
            id=controller.get_id(),
            guid=controller.get_guid(),
            num_axes=controller.get_numaxes(),
            num_buttons=controller.get_numbuttons(),
            num_hats=controller.get_numhats(),
            power_level=controller.get_power_level()
        )
    
    def get_controller_name(self, index: int) -> str:
        """Get controller name at specified index."""
        controller = self.get_controller(index)
        return controller.get_name() if controller else "Unknown"
    
    def set_controller_change_callback(self, callback: Callable[[int], None]):
        """Set callback to be called when controller count changes."""
        self._on_controller_change = callback
    
    def cleanup(self):
        """Clean up all controllers."""
        for controller in self._controllers:
            try:
                controller.stop_rumble()
                controller.quit()
            except:
                pass
        self._controllers.clear()
        pygame.quit()
