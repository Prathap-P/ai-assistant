"""Action executor for performing actions using pyautogui."""

import logging
import time

import pyautogui

from .types import (
    Action,
    ClickAction,
    TypeAction,
    MoveAction,
    KeyAction,
    WaitAction,
    DoneAction
)

logger = logging.getLogger(__name__)


class ActionExecutor:
    """Execute actions using pyautogui."""
    
    def __init__(self, move_duration: float = 0.2):
        """
        Initialize executor.
        
        Args:
            move_duration: Duration for mouse movements (seconds)
        """
        self.move_duration = move_duration
        # Set pyautogui pause between actions
        pyautogui.PAUSE = 0.1
    
    def execute(self, action: Action, dry_run: bool = False) -> bool:
        """
        Execute an action.
        
        Args:
            action: Action to execute
            dry_run: If True, log action without executing
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if dry_run:
                logger.info(f"[DRY RUN] Would execute: {action}")
                return True
            
            if isinstance(action, ClickAction):
                return self._execute_click(action)
            elif isinstance(action, TypeAction):
                return self._execute_type(action)
            elif isinstance(action, MoveAction):
                return self._execute_move(action)
            elif isinstance(action, KeyAction):
                return self._execute_key(action)
            elif isinstance(action, WaitAction):
                return self._execute_wait(action)
            elif isinstance(action, DoneAction):
                return self._execute_done(action)
            else:
                logger.error(f"Unknown action type: {type(action)}")
                return False
                
        except Exception as e:
            logger.error(f"Error executing action {action}: {e}")
            return False
    
    def _execute_click(self, action: ClickAction) -> bool:
        """Execute click action."""
        logger.info(f"Clicking {action.button} button at ({action.x}, {action.y})")
        
        # Map button names
        button_map = {
            "left": "left",
            "right": "right",
            "middle": "middle"
        }
        button = button_map.get(action.button, "left")
        
        pyautogui.click(x=action.x, y=action.y, button=button)
        return True
    
    def _execute_type(self, action: TypeAction) -> bool:
        """Execute type action."""
        logger.info(f"Typing text: {action.text[:50]}...")
        pyautogui.write(action.text, interval=0.05)
        return True
    
    def _execute_move(self, action: MoveAction) -> bool:
        """Execute move action."""
        logger.info(f"Moving mouse to ({action.x}, {action.y})")
        pyautogui.moveTo(action.x, action.y, duration=self.move_duration)
        return True
    
    def _execute_key(self, action: KeyAction) -> bool:
        """Execute keyboard shortcut action."""
        logger.info(f"Pressing keys: {action.keys}")
        
        if not action.keys:
            logger.warning("No keys specified")
            return False
        
        # Map common key names to pyautogui names
        key_map = {
            "command": "command",
            "cmd": "command",
            "control": "ctrl",
            "ctrl": "ctrl",
            "option": "option",
            "opt": "option",
            "alt": "alt",
            "shift": "shift",
            "enter": "enter",
            "return": "return",
            "escape": "escape",
            "esc": "escape",
            "tab": "tab",
            "space": "space",
            "backspace": "backspace",
            "delete": "delete",
            "up": "up",
            "down": "down",
            "left": "left",
            "right": "right",
        }
        
        # Map keys
        mapped_keys = [key_map.get(k.lower(), k) for k in action.keys]
        
        # Execute hotkey
        pyautogui.hotkey(*mapped_keys)
        return True
    
    def _execute_wait(self, action: WaitAction) -> bool:
        """Execute wait action."""
        logger.info(f"Waiting {action.seconds} seconds")
        time.sleep(action.seconds)
        return True
    
    def _execute_done(self, action: DoneAction) -> bool:
        """Execute done action."""
        logger.info(f"Task completed: {action.message}")
        return True
