"""Safety manager for controlling action execution."""

import json
import logging
import time
from enum import Enum
from pathlib import Path
from typing import Optional, List
from collections import deque

from ..actions.types import Action

logger = logging.getLogger(__name__)


class SafetyMode(Enum):
    """Safety mode configuration."""
    DRY_RUN = "dry-run"
    WHITELIST = "whitelist"
    SUPERVISED = "supervised"
    AUTONOMOUS = "autonomous"


class SafetyManager:
    """Manage safety checks and action approval."""
    
    def __init__(
        self,
        mode: SafetyMode = SafetyMode.DRY_RUN,
        whitelist_path: Optional[Path] = None,
        max_actions_per_minute: int = 10
    ):
        """
        Initialize safety manager.
        
        Args:
            mode: Safety mode
            whitelist_path: Path to whitelist config JSON
            max_actions_per_minute: Rate limit for actions
        """
        self.mode = mode
        self.max_actions_per_minute = max_actions_per_minute
        self.action_history: deque = deque(maxlen=max_actions_per_minute)
        
        # Load whitelist if provided
        self.whitelist = self._load_whitelist(whitelist_path) if whitelist_path else {}
        
        logger.info(f"Safety manager initialized in {mode.value} mode")
    
    def approve_action(self, action: Action) -> bool:
        """
        Check if action should be approved for execution.
        
        Args:
            action: Action to approve
            
        Returns:
            True if approved, False if rejected
        """
        # Check rate limit
        if not self._check_rate_limit():
            logger.warning("Rate limit exceeded, action rejected")
            return False
        
        # Check based on mode
        if self.mode == SafetyMode.DRY_RUN:
            # Always approve but won't execute
            return True
        
        elif self.mode == SafetyMode.WHITELIST:
            return self._check_whitelist(action)
        
        elif self.mode == SafetyMode.SUPERVISED:
            return self._request_user_approval(action)
        
        elif self.mode == SafetyMode.AUTONOMOUS:
            # Approve all actions (still subject to rate limit)
            return True
        
        return False
    
    def record_action(self, action: Action):
        """Record action for rate limiting."""
        self.action_history.append(time.time())
    
    def _check_rate_limit(self) -> bool:
        """Check if we're within rate limit."""
        now = time.time()
        
        # Remove actions older than 1 minute
        while self.action_history and now - self.action_history[0] > 60:
            self.action_history.popleft()
        
        # Check if we're at limit
        return len(self.action_history) < self.max_actions_per_minute
    
    def _check_whitelist(self, action: Action) -> bool:
        """Check if action is in whitelist."""
        action_type = action.action
        
        # Check if action type is whitelisted
        if action_type not in self.whitelist.get("allowed_actions", []):
            logger.warning(f"Action type '{action_type}' not in whitelist")
            return False
        
        # Additional coordinate checks for click/move actions
        if hasattr(action, 'x') and hasattr(action, 'y'):
            regions = self.whitelist.get("allowed_regions", [])
            if regions:
                # Check if coordinates are in any allowed region
                for region in regions:
                    if self._point_in_region(
                        action.x, action.y,
                        region['x'], region['y'],
                        region['width'], region['height']
                    ):
                        return True
                
                logger.warning(f"Coordinates ({action.x}, {action.y}) not in allowed regions")
                return False
        
        return True
    
    def _point_in_region(
        self,
        px: int, py: int,
        rx: int, ry: int,
        rw: int, rh: int
    ) -> bool:
        """Check if point is in region."""
        return rx <= px < rx + rw and ry <= py < ry + rh
    
    def _request_user_approval(self, action: Action) -> bool:
        """Request user approval for action."""
        print(f"\n{'='*60}")
        print(f"ACTION APPROVAL REQUEST")
        print(f"{'='*60}")
        print(f"Action: {action}")
        print(f"{'='*60}")
        
        while True:
            response = input("Approve this action? (y/n/q to quit): ").lower().strip()
            
            if response == 'y':
                logger.info("Action approved by user")
                return True
            elif response == 'n':
                logger.info("Action rejected by user")
                return False
            elif response == 'q':
                logger.info("User requested quit")
                raise KeyboardInterrupt("User quit during approval")
            else:
                print("Please enter 'y', 'n', or 'q'")
    
    def _load_whitelist(self, path: Path) -> dict:
        """Load whitelist configuration from JSON file."""
        try:
            if path.exists():
                with open(path, 'r') as f:
                    whitelist = json.load(f)
                logger.info(f"Loaded whitelist from {path}")
                return whitelist
            else:
                logger.warning(f"Whitelist file not found: {path}")
                return {}
        except Exception as e:
            logger.error(f"Error loading whitelist: {e}")
            return {}
