#!/usr/bin/env python3
"""
Example: Simple vision-based action demo

This script demonstrates a single vision analysis without the full agent loop.
Useful for testing the vision model's action generation.
"""

import sys
import os
import base64

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.capture import ScreenCapture
from src.llm import VisionClient
from src.actions import ActionParser
from src.config import load_settings


def main():
    """Run a single vision analysis."""
    print("="*60)
    print("Single Vision Analysis Demo")
    print("="*60)
    
    # Load settings
    settings = load_settings()
    
    # Initialize components
    print("\n1. Initializing components...")
    screen_capture = ScreenCapture(max_size=settings.max_image_size)
    vision_client = VisionClient(
        base_url=settings.lm_studio_url,
        model_name=settings.model_name
    )
    action_parser = ActionParser()
    
    # Test connection
    print("\n2. Testing LM Studio connection...")
    if not vision_client.test_connection():
        print("❌ Failed to connect to LM Studio")
        return 1
    
    # Capture screen
    print("\n3. Capturing screen...")
    screenshot_base64 = screen_capture.capture_active_window()
    print(f"✅ Captured {len(screenshot_base64)} bytes")
    
    # Analyze
    print("\n4. Analyzing with vision model...")
    user_goal = input("\nEnter your goal (or press Enter for autonomous): ").strip()
    
    response = vision_client.analyze_screen(
        screenshot_base64=screenshot_base64,
        user_prompt=user_goal if user_goal else None
    )
    
    print("\n" + "="*60)
    print("Model Response:")
    print("="*60)
    print(response)
    print("="*60)
    
    # Parse action
    print("\n5. Parsing action...")
    action = action_parser.parse(response)
    
    if action:
        print(f"\n✅ Parsed action: {action}")
    else:
        print("\n❌ Failed to parse action")
    
    print("\n" + "="*60)
    print("Demo complete!")
    print("="*60)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
