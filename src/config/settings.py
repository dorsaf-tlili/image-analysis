"""Configuration settings for the image analysis application."""
import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import field_validator, ConfigDict


class Settings(BaseSettings):
    """Application settings with Azure storage configuration."""
    
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )
    
    azure_storage_account_name: str
    azure_storage_container_name: str
    azure_storage_connection_string: Optional[str] = None
    output_dir: str = "./output"
    log_level: str = "INFO"
    batch_size: int = 50
    max_workers: int = 4
    
    @field_validator('output_dir')
    @classmethod
    def create_output_dir(cls, v):
        """Create output directory if it doesn't exist."""
        os.makedirs(v, exist_ok=True)
        return v