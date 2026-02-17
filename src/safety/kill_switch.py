"""Emergency stop system using keyboard listener."""

import logging
import threading

from pynput import keyboard

logger = logging.getLogger(__name__)


class KillSwitch:
    """Emergency stop mechanism for the agent."""
    
    def __init__(self, hotkey: set = None):
        """
        Initialize kill switch.
        
        Args:
            hotkey: Set of keys for emergency stop (default: Cmd+Shift+Esc)
        """
        if hotkey is None:
            # Default: Command + Shift + Escape
            self.hotkey = {
                keyboard.Key.cmd,
                keyboard.Key.shift,
                keyboard.Key.esc
            }
        else:
            self.hotkey = hotkey
        
        self.current_keys = set()
        self.stop_event = threading.Event()
        self.listener = None
        
    def start(self):
        """Start listening for kill switch hotkey."""
        logger.info(f"Kill switch activated. Press Cmd+Shift+Esc to stop agent.")
        
        self.listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release
        )
        self.listener.start()
    
    def stop(self):
        """Stop listening."""
        if self.listener:
            self.listener.stop()
            logger.info("Kill switch deactivated")
    
    def is_stopped(self) -> bool:
        """Check if stop has been triggered."""
        return self.stop_event.is_set()
    
    def _on_press(self, key):
        """Handle key press."""
        self.current_keys.add(key)
        
        # Check if hotkey combination is pressed
        if self.hotkey.issubset(self.current_keys):
            logger.warning("EMERGENCY STOP TRIGGERED!")
            self.stop_event.set()
            return False  # Stop listener
    
    def _on_release(self, key):
        """Handle key release."""
        try:
            self.current_keys.discard(key)
        except KeyError:
            pass
