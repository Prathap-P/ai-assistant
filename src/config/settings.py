"""Configuration settings for the agent."""

from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Agent configuration settings."""
    
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        case_sensitive=False,
        extra='ignore'
    )
    
    # LM Studio Configuration
    lm_studio_url: str = Field(
        default="http://localhost:1234/v1",
        description="LM Studio API base URL"
    )
    model_name: str = Field(
        default="qwen-vl",
        description="Vision model name"
    )
    
    # Safety Configuration
    safety_mode: str = Field(
        default="dry-run",
        description="Safety mode: dry-run, whitelist, supervised, autonomous"
    )
    max_actions_per_minute: int = Field(
        default=10,
        description="Maximum actions per minute"
    )
    whitelist_path: Optional[str] = Field(
        default="config/whitelist.json",
        description="Path to whitelist configuration"
    )
    
    # Capture Configuration
    capture_interval: float = Field(
        default=3.0,
        description="Seconds between screen captures"
    )
    max_image_size: int = Field(
        default=1024,
        description="Maximum width/height for screenshots"
    )
    
    # Agent Configuration
    context_window_size: int = Field(
        default=5,
        description="Number of previous interactions to keep in context"
    )
    user_goal: Optional[str] = Field(
        default=None,
        description="Optional user goal/instruction for the agent"
    )
    
    # Logging Configuration
    log_level: str = Field(
        default="INFO",
        description="Logging level: DEBUG, INFO, WARNING, ERROR"
    )
    log_dir: str = Field(
        default="logs",
        description="Directory for log files"
    )
    
    def get_whitelist_path(self) -> Optional[Path]:
        """Get whitelist path as Path object."""
        if self.whitelist_path:
            return Path(self.whitelist_path)
        return None
    
    def get_log_dir(self) -> Path:
        """Get log directory as Path object."""
        return Path(self.log_dir)


def load_settings() -> Settings:
    """Load settings from environment."""
    return Settings()
