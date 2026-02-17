"""Action type definitions."""

from dataclasses import dataclass
from typing import List, Literal, Optional


@dataclass
class BaseAction:
    """Base class for all actions."""
    action: str
    reasoning: Optional[str] = None


@dataclass
class ClickAction(BaseAction):
    """Click action."""
    action: Literal["click"] = "click"
    x: int = 0
    y: int = 0
    button: Literal["left", "right", "middle"] = "left"


@dataclass
class TypeAction(BaseAction):
    """Type text action."""
    action: Literal["type"] = "type"
    text: str = ""


@dataclass
class MoveAction(BaseAction):
    """Move mouse action."""
    action: Literal["move"] = "move"
    x: int = 0
    y: int = 0


@dataclass
class KeyAction(BaseAction):
    """Keyboard shortcut action."""
    action: Literal["key"] = "key"
    keys: List[str] = None
    
    def __post_init__(self):
        if self.keys is None:
            self.keys = []


@dataclass
class WaitAction(BaseAction):
    """Wait action."""
    action: Literal["wait"] = "wait"
    seconds: float = 1.0


@dataclass
class DoneAction(BaseAction):
    """Task completion action."""
    action: Literal["done"] = "done"
    message: str = "Task completed"


# Type alias for any action
Action = ClickAction | TypeAction | MoveAction | KeyAction | WaitAction | DoneAction
