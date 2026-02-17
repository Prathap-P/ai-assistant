"""Action parser for extracting actions from model output."""

import json
import logging
import re
from typing import Optional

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


class ActionParser:
    """Parse action JSON from model output."""
    
    @staticmethod
    def parse(response: str) -> Optional[Action]:
        """
        Parse action from model response.
        
        Args:
            response: Model response text
            
        Returns:
            Parsed Action object or None if parsing fails
        """
        try:
            # Extract JSON from response (handle markdown code blocks)
            json_str = ActionParser._extract_json(response)
            
            if not json_str:
                logger.error("No JSON found in response")
                return None
            
            # Parse JSON
            data = json.loads(json_str)
            
            # Get action type
            action_type = data.get("action")
            
            if not action_type:
                logger.error("No 'action' field in JSON")
                return None
            
            # Create appropriate action object
            reasoning = data.get("reasoning")
            
            if action_type == "click":
                return ClickAction(
                    x=int(data.get("x", 0)),
                    y=int(data.get("y", 0)),
                    button=data.get("button", "left"),
                    reasoning=reasoning
                )
            
            elif action_type == "type":
                return TypeAction(
                    text=data.get("text", ""),
                    reasoning=reasoning
                )
            
            elif action_type == "move":
                return MoveAction(
                    x=int(data.get("x", 0)),
                    y=int(data.get("y", 0)),
                    reasoning=reasoning
                )
            
            elif action_type == "key":
                return KeyAction(
                    keys=data.get("keys", []),
                    reasoning=reasoning
                )
            
            elif action_type == "wait":
                return WaitAction(
                    seconds=float(data.get("seconds", 1.0)),
                    reasoning=reasoning
                )
            
            elif action_type == "done":
                return DoneAction(
                    message=data.get("message", "Task completed"),
                    reasoning=reasoning
                )
            
            else:
                logger.error(f"Unknown action type: {action_type}")
                return None
                
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {e}")
            return None
        except Exception as e:
            logger.error(f"Error parsing action: {e}")
            return None
    
    @staticmethod
    def _extract_json(text: str) -> Optional[str]:
        """
        Extract JSON string from text (handle markdown code blocks).
        
        Args:
            text: Text that may contain JSON
            
        Returns:
            JSON string or None
        """
        # Remove markdown code blocks
        text = text.strip()
        
        # Try to find JSON in code blocks
        code_block_pattern = r'```(?:json)?\s*(\{.*?\})\s*```'
        match = re.search(code_block_pattern, text, re.DOTALL)
        if match:
            return match.group(1)
        
        # Try to find raw JSON
        json_pattern = r'\{.*?\}'
        match = re.search(json_pattern, text, re.DOTALL)
        if match:
            return match.group(0)
        
        return None
