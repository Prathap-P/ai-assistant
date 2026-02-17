"""Main entry point for the AI Vision Agent."""

import argparse
import sys
from pathlib import Path

from .config import load_settings, Settings
from .utils import setup_logging
from .agent import AgentLoop


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="AI Vision Agent - Control your computer with vision AI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run in dry-run mode (default)
  python -m src.main
  
  # Run in whitelist mode
  python -m src.main --mode whitelist
  
  # Run in supervised mode
  python -m src.main --mode supervised
  
  # Run with custom interval
  python -m src.main --interval 5
  
  # Run with user goal
  python -m src.main --goal "Open Chrome and search for Python tutorials"
        """
    )
    
    parser.add_argument(
        '--mode',
        type=str,
        choices=['dry-run', 'whitelist', 'supervised', 'autonomous'],
        help='Safety mode (overrides .env setting)'
    )
    
    parser.add_argument(
        '--interval',
        type=float,
        help='Capture interval in seconds (overrides .env setting)'
    )
    
    parser.add_argument(
        '--goal',
        type=str,
        help='User goal/instruction for the agent'
    )
    
    parser.add_argument(
        '--log-level',
        type=str,
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='Logging level (overrides .env setting)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Shortcut for --mode dry-run'
    )
    
    return parser.parse_args()


def print_banner():
    """Print startup banner."""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║            AI VISION AGENT FOR MACOS CONTROL             ║
║                                                           ║
║  Powered by: Qwen Vision Model + PyAutoGUI + LM Studio  ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
    """
    print(banner)


def check_permissions():
    """Check and warn about required macOS permissions."""
    print("\n⚠️  IMPORTANT: macOS Permissions Required")
    print("=" * 60)
    print("This agent requires the following permissions:")
    print("1. Accessibility - For keyboard/mouse control")
    print("2. Screen Recording - For capturing screenshots")
    print("\nIf not granted, you'll see permission prompts.")
    print("Grant these in: System Preferences → Security & Privacy → Privacy")
    print("=" * 60 + "\n")


def main():
    """Main entry point."""
    # Parse arguments
    args = parse_args()
    
    # Print banner
    print_banner()
    
    # Load settings
    settings = load_settings()
    
    # Override settings with CLI arguments
    if args.mode:
        settings.safety_mode = args.mode
    elif args.dry_run:
        settings.safety_mode = 'dry-run'
    
    if args.interval:
        settings.capture_interval = args.interval
    
    if args.goal:
        settings.user_goal = args.goal
    
    if args.log_level:
        settings.log_level = args.log_level
    
    # Setup logging
    setup_logging(settings.get_log_dir(), settings.log_level)
    
    # Check permissions
    check_permissions()
    
    # Print configuration
    print("Configuration:")
    print(f"  LM Studio URL: {settings.lm_studio_url}")
    print(f"  Model: {settings.model_name}")
    print(f"  Safety Mode: {settings.safety_mode}")
    print(f"  Capture Interval: {settings.capture_interval}s")
    print(f"  Max Actions/Min: {settings.max_actions_per_minute}")
    if settings.user_goal:
        print(f"  User Goal: {settings.user_goal}")
    print()
    
    # Confirmation prompt
    if settings.safety_mode == 'autonomous':
        print("⚠️  WARNING: Running in AUTONOMOUS mode!")
        print("The agent will execute actions WITHOUT confirmation.")
        response = input("Are you sure you want to continue? (yes/no): ")
        if response.lower() != 'yes':
            print("Aborted.")
            return
    
    try:
        # Create and run agent
        agent = AgentLoop(settings)
        agent.run()
        
    except KeyboardInterrupt:
        print("\n\nAgent stopped by user.")
    except Exception as e:
        print(f"\n\nFatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
