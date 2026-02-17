#!/usr/bin/env python3
"""Test connection to LM Studio."""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.llm import VisionClient
from src.config import load_settings


def main():
    """Test LM Studio connection."""
    print("="*60)
    print("LM Studio Connection Test")
    print("="*60)
    
    # Load settings
    settings = load_settings()
    
    print(f"\nLM Studio URL: {settings.lm_studio_url}")
    print(f"Model Name: {settings.model_name}")
    
    # Create client
    client = VisionClient(
        base_url=settings.lm_studio_url,
        model_name=settings.model_name
    )
    
    # Test connection
    print("\nTesting connection...")
    
    if client.test_connection():
        print("\n✅ Successfully connected to LM Studio!")
        print("\nMake sure your Qwen vision model is loaded in LM Studio.")
        return 0
    else:
        print("\n❌ Failed to connect to LM Studio.")
        print("\nTroubleshooting:")
        print("1. Make sure LM Studio is running")
        print("2. Check that the local server is enabled in LM Studio")
        print("3. Verify the URL in .env matches LM Studio's server URL")
        print(f"   Current URL: {settings.lm_studio_url}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
