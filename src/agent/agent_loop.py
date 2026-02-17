"""Main agent loop orchestrating the vision-action cycle."""

import logging
import time
from collections import deque
from enum import Enum
from typing import Optional, List, Dict

from ..capture import ScreenCapture
from ..llm import VisionClient
from ..actions import (
    ActionParser,
    ActionExecutor,
    ActionValidator,
    DoneAction
)
from ..safety import SafetyManager, SafetyMode, KillSwitch
from ..config import Settings

logger = logging.getLogger(__name__)


class AgentState(Enum):
    """Agent state machine states."""
    IDLE = "idle"
    CAPTURING = "capturing"
    ANALYZING = "analyzing"
    VALIDATING = "validating"
    EXECUTING = "executing"
    ERROR = "error"
    STOPPED = "stopped"


class AgentLoop:
    """Main agent loop for vision-based computer control."""
    
    def __init__(self, settings: Settings):
        """
        Initialize agent loop.
        
        Args:
            settings: Configuration settings
        """
        self.settings = settings
        self.state = AgentState.IDLE
        
        # Initialize components
        self.screen_capture = ScreenCapture(
            max_size=settings.max_image_size
        )
        
        self.vision_client = VisionClient(
            base_url=settings.lm_studio_url,
            model_name=settings.model_name
        )
        
        self.action_parser = ActionParser()
        self.action_executor = ActionExecutor()
        self.action_validator = ActionValidator()
        
        # Initialize safety system
        safety_mode = SafetyMode(settings.safety_mode)
        self.safety_manager = SafetyManager(
            mode=safety_mode,
            whitelist_path=settings.get_whitelist_path(),
            max_actions_per_minute=settings.max_actions_per_minute
        )
        
        self.kill_switch = KillSwitch()
        
        # Context window for conversation history
        self.context: deque = deque(maxlen=settings.context_window_size)
        
        # Statistics
        self.iteration_count = 0
        self.action_count = 0
        self.error_count = 0
        
        logger.info("Agent loop initialized")
    
    def run(self):
        """Run the main agent loop."""
        logger.info("Starting agent loop")
        print("\n" + "="*60)
        print("AI VISION AGENT STARTED")
        print("="*60)
        print(f"Safety Mode: {self.settings.safety_mode}")
        print(f"Capture Interval: {self.settings.capture_interval}s")
        print(f"Emergency Stop: Press Cmd+Shift+Esc")
        print("="*60 + "\n")
        
        # Start kill switch
        self.kill_switch.start()
        
        try:
            # Test LM Studio connection
            if not self.vision_client.test_connection():
                logger.error("Failed to connect to LM Studio. Please ensure it's running.")
                return
            
            # Main loop
            while not self.kill_switch.is_stopped():
                try:
                    self._run_iteration()
                    
                    # Sleep before next iteration
                    time.sleep(self.settings.capture_interval)
                    
                except KeyboardInterrupt:
                    logger.info("Received keyboard interrupt")
                    break
                except Exception as e:
                    logger.error(f"Error in agent loop: {e}", exc_info=True)
                    self.error_count += 1
                    self.state = AgentState.ERROR
                    
                    # Continue after brief pause
                    time.sleep(2)
                    self.state = AgentState.IDLE
            
        finally:
            self._shutdown()
    
    def _run_iteration(self):
        """Run a single iteration of the agent loop."""
        self.iteration_count += 1
        logger.info(f"\n{'='*60}")
        logger.info(f"Iteration {self.iteration_count}")
        logger.info(f"{'='*60}")
        
        # Capture screen
        self.state = AgentState.CAPTURING
        logger.info("Capturing screen...")
        screenshot_base64 = self.screen_capture.capture_active_window()
        
        # Analyze with vision model
        self.state = AgentState.ANALYZING
        logger.info("Analyzing screen with vision model...")
        
        response = self.vision_client.analyze_screen(
            screenshot_base64=screenshot_base64,
            user_prompt=self.settings.user_goal,
            context_messages=list(self.context)
        )
        
        logger.info(f"Model response: {response[:200]}...")
        
        # Parse action
        action = self.action_parser.parse(response)
        
        if not action:
            logger.warning("Failed to parse action from response")
            return
        
        logger.info(f"Parsed action: {action}")
        
        # Validate action
        self.state = AgentState.VALIDATING
        is_valid, error_msg = self.action_validator.validate(action)
        
        if not is_valid:
            logger.error(f"Action validation failed: {error_msg}")
            return
        
        # Check safety approval
        if not self.safety_manager.approve_action(action):
            logger.warning("Action rejected by safety manager")
            return
        
        # Execute action
        self.state = AgentState.EXECUTING
        
        # Determine if dry run
        dry_run = self.safety_manager.mode == SafetyMode.DRY_RUN
        
        success = self.action_executor.execute(action, dry_run=dry_run)
        
        if success:
            self.action_count += 1
            self.safety_manager.record_action(action)
            logger.info(f"Action executed successfully (total: {self.action_count})")
            
            # Update context
            self._update_context(screenshot_base64, action, response)
            
            # Check if task is done
            if isinstance(action, DoneAction):
                logger.info(f"Task completed: {action.message}")
                self.state = AgentState.STOPPED
                raise KeyboardInterrupt("Task completed")
        else:
            logger.error("Action execution failed")
        
        self.state = AgentState.IDLE
    
    def _update_context(self, screenshot: str, action, response: str):
        """Update conversation context."""
        # Add to context (simplified - just keep track of actions)
        # In a more sophisticated version, you'd include the full message history
        self.context.append({
            "role": "assistant",
            "content": response
        })
    
    def _shutdown(self):
        """Shutdown agent gracefully."""
        logger.info("\nShutting down agent...")
        
        # Stop kill switch
        self.kill_switch.stop()
        
        # Print statistics
        print("\n" + "="*60)
        print("AGENT STATISTICS")
        print("="*60)
        print(f"Total Iterations: {self.iteration_count}")
        print(f"Actions Executed: {self.action_count}")
        print(f"Errors: {self.error_count}")
        print("="*60 + "\n")
        
        logger.info("Agent stopped")
