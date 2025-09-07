"""
Configuration settings for the FastAPI application.

This module contains all configuration settings that can be easily
modified without changing the core application logic.
"""

from pydantic_settings import BaseSettings
from typing import Optional
from pathlib import Path
import json


class Settings(BaseSettings):
    """
    Application settings using Pydantic BaseSettings.
    Allows for easy configuration management through environment variables
    or configuration files.
    """

    # Application settings
    app_name: str = "Multi-Layer FastAPI Application"
    app_version: str = "1.0.0"
    debug: bool = True

    # Server settings
    host: str = "0.0.0.0"
    port: int = 5000

    # Database settings
    db_type: str = "postgresql"
    db_host: Optional[str] = None
    db_port: int = 5432
    db_name: Optional[str] = None
    db_user: Optional[str] = None
    db_password: Optional[str] = None

    @property
    def database_url(self) -> Optional[str]:
        """
        Construct database URL from individual components.
        
        Returns:
            Database connection string or None if required components are missing
        """
        if not all([self.db_host, self.db_name, self.db_user, self.db_password]):
            return None
        
        return f"{self.db_type}://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    class Config:
        # Environment variables will override these defaults
        env_file = ".env"
        env_file_encoding = "utf-8"


def load_settings() -> Settings:
    """
    Load settings from JSON configuration if available, otherwise defaults.
    """
    settings = Settings()
    config_path = Path(
        __file__).resolve().parent.parent / "database_config.json"

    if config_path.exists():
        with open(config_path, "r") as f:
            data = json.load(f)
            settings.db_type = data.get("type", settings.db_type)
            settings.db_host = data.get("host", settings.db_host)
            settings.db_port = data.get("port", settings.db_port)
            settings.db_name = data.get("database", settings.db_name)
            settings.db_user = data.get("username", settings.db_user)
            settings.db_password = data.get("password", settings.db_password)

    return settings

@property
def database_url(self) -> str:
    if self.db_host and self.db_user and self.db_password and self.db_name:
        return f"postgresql+psycopg2://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"
    return None

# Global settings instance
settings = load_settings()
