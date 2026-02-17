"""Logging utilities."""

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler


def setup_logging(log_dir: Path, log_level: str = "INFO"):
    """
    Setup logging configuration.
    
    Args:
        log_dir: Directory for log files
        log_level: Logging level
    """
    # Create log directory
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Convert level string to logging constant
    level = getattr(logging, log_level.upper(), logging.INFO)
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    
    # Clear existing handlers
    root_logger.handlers.clear()
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(simple_formatter)
    root_logger.addHandler(console_handler)
    
    # File handler for general logs
    log_file = log_dir / "agent.log"
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(detailed_formatter)
    root_logger.addHandler(file_handler)
    
    # File handler for action audit trail
    action_log_file = log_dir / "actions.log"
    action_handler = RotatingFileHandler(
        action_log_file,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5
    )
    action_handler.setLevel(logging.INFO)
    action_handler.setFormatter(detailed_formatter)
    
    # Add action handler to actions logger
    action_logger = logging.getLogger('src.actions')
    action_logger.addHandler(action_handler)
    
    logging.info(f"Logging initialized. Log directory: {log_dir}")
    logging.info(f"Log level: {log_level}")
