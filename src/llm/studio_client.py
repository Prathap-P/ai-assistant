"""LM Studio client for vision model interaction."""

import logging
from typing import Optional

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """You are a computer control agent that can see the screen and control the mouse and keyboard.

You must respond ONLY with valid JSON in this exact format:

For clicking at a position:
{"action": "click", "x": 100, "y": 200, "button": "left"}

For typing text:
{"action": "type", "text": "hello world"}

For moving the mouse:
{"action": "move", "x": 100, "y": 200}

For pressing keyboard shortcuts (use key names like: "enter", "escape", "tab", "space", "backspace", "delete", "command", "shift", "control", "option"):
{"action": "key", "keys": ["command", "c"]}

For waiting (in seconds):
{"action": "wait", "seconds": 2.0}

For completing the task:
{"action": "done", "message": "Task completed successfully"}

IMPORTANT RULES:
1. Always output valid JSON only, no other text
2. Coordinates are in pixels from top-left corner (0, 0)
3. Choose actions carefully based on what you see in the screenshot
4. For buttons: "left", "right", or "middle"
5. Be precise with coordinates
6. Explain your reasoning briefly in a "reasoning" field if needed

Example with reasoning:
{"action": "click", "x": 150, "y": 300, "button": "left", "reasoning": "Clicking the Save button"}
"""


class VisionClient:
    """Client for interacting with LM Studio vision model."""
    
    def __init__(
        self,
        base_url: str = "http://localhost:1234/v1",
        model_name: str = "qwen-vl",
        timeout: int = 60
    ):
        """
        Initialize LM Studio client.
        
        Args:
            base_url: LM Studio API base URL
            model_name: Name of the vision model
            timeout: Request timeout in seconds
        """
        self.client = OpenAI(
            base_url=base_url,
            api_key="not-needed"  # LM Studio doesn't require API key
        )
        self.model_name = model_name
        self.timeout = timeout
        
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True
    )
    def analyze_screen(
        self,
        screenshot_base64: str,
        user_prompt: Optional[str] = None,
        context_messages: Optional[list] = None
    ) -> str:
        """
        Send screenshot to vision model and get action response.
        
        Args:
            screenshot_base64: Base64 encoded screenshot
            user_prompt: Optional user instruction/goal
            context_messages: Optional previous conversation context
            
        Returns:
            Model response text (should be JSON)
        """
        # Build messages
        messages = []
        
        # Add system prompt
        messages.append({
            "role": "system",
            "content": SYSTEM_PROMPT
        })
        
        # Add context if provided
        if context_messages:
            messages.extend(context_messages)
        
        # Add current screenshot with prompt
        user_content = []
        
        if user_prompt:
            user_content.append({
                "type": "text",
                "text": f"User goal: {user_prompt}\n\nBased on the current screen, what action should be taken? Respond with JSON only."
            })
        else:
            user_content.append({
                "type": "text",
                "text": "Analyze the screen and decide the next action. Respond with JSON only."
            })
        
        user_content.append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/png;base64,{screenshot_base64}"
            }
        })
        
        messages.append({
            "role": "user",
            "content": user_content
        })
        
        logger.debug(f"Sending request to LM Studio with {len(messages)} messages")
        
        try:
            # Make API call
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=0.7,
                max_tokens=500,
                timeout=self.timeout
            )
            
            # Extract response
            result = response.choices[0].message.content
            logger.debug(f"Received response: {result[:200]}...")
            
            return result
            
        except Exception as e:
            logger.error(f"Error calling LM Studio API: {e}")
            raise
    
    def test_connection(self) -> bool:
        """
        Test connection to LM Studio.
        
        Returns:
            True if connection successful
        """
        try:
            models = self.client.models.list()
            logger.info(f"Connected to LM Studio. Available models: {[m.id for m in models.data]}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to LM Studio: {e}")
            return False
