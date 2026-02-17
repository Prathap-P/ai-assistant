"""Action validator for checking action safety."""

import logging
from typing import Tuple

import pyautogui

from .types import Action, ClickAction, MoveAction, TypeAction

logger = logging.getLogger(__name__)


class ActionValidator:
    """Validate actions before execution."""
    
    def __init__(self):
        """Initialize validator."""
        self.screen_width, self.screen_height = pyautogui.size()
    
    def validate(self, action: Action) -> Tuple[bool, str]:
        """
        Validate an action.
        
        Args:
            action: Action to validate
            
        Returns:
            (is_valid, error_message) tuple
        """
        try:
            if isinstance(action, (ClickAction, MoveAction)):
                return self._validate_coordinates(action.x, action.y)
            elif isinstance(action, TypeAction):
                return self._validate_text(action.text)
            else:
                # Other actions are generally safe
                return True, ""
                
        except Exception as e:
            logger.error(f"Error validating action: {e}")
            return False, str(e)
    
    def _validate_coordinates(self, x: int, y: int) -> Tuple[bool, str]:
        """Validate screen coordinates."""
        if x < 0 or x >= self.screen_width:
            return False, f"X coordinate {x} out of bounds (0-{self.screen_width})"
        
        if y < 0 or y >= self.screen_height:
            return False, f"Y coordinate {y} out of bounds (0-{self.screen_height})"
        
        return True, ""
    
    def _validate_text(self, text: str) -> Tuple[bool, str]:
        """Validate text for typing (check for dangerous content)."""
        # Check for shell commands or dangerous patterns
        dangerous_patterns = [
            "rm -rf",
            "sudo",
            "rm -r",
            "del /f",
            "> /dev/",
            "mkfs",
            "dd if=",
        ]
        
        text_lower = text.lower()
        for pattern in dangerous_patterns:
            if pattern in text_lower:
                return False, f"Potentially dangerous text pattern detected: {pattern}"
        
        # Check text length
        if len(text) > 10000:
            return False, "Text too long (max 10000 characters)"
        
        return True, ""
