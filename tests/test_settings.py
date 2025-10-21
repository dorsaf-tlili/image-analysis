"""Tests for settings configuration."""
import pytest
import os
from unittest.mock import patch

from src.config.settings import Settings


class TestSettings:
    """Test cases for Settings configuration."""
    
    def test_settings_from_env(self):
        """Test settings loading from environment variables."""
        env_vars = {
            'AZURE_STORAGE_ACCOUNT_NAME': 'testaccount',
            'AZURE_STORAGE_CONTAINER_NAME': 'testcontainer',
            'OUTPUT_DIR': './test_output',
            'LOG_LEVEL': 'DEBUG'
        }
        
        with patch.dict(os.environ, env_vars):
            settings = Settings()
            
            assert settings.azure_storage_account_name == 'testaccount'
            assert settings.azure_storage_container_name == 'testcontainer'
            assert settings.output_dir == './test_output'
            assert settings.log_level == 'DEBUG'
    
    def test_default_values(self):
        """Test default configuration values."""
        with patch.dict(os.environ, {
            'AZURE_STORAGE_ACCOUNT_NAME': 'test',
            'AZURE_STORAGE_CONTAINER_NAME': 'test'
        }):
            settings = Settings()
            
            assert settings.batch_size == 50
            assert settings.max_workers == 4
            assert settings.log_level == 'INFO'
    
    def test_output_dir_creation(self, tmp_path):
        """Test that output directory is created."""
        output_dir = tmp_path / "test_output"
        
        with patch.dict(os.environ, {
            'AZURE_STORAGE_ACCOUNT_NAME': 'test',
            'AZURE_STORAGE_CONTAINER_NAME': 'test',
            'OUTPUT_DIR': str(output_dir)
        }):
            settings = Settings()
            
            assert output_dir.exists()
            assert settings.output_dir == str(output_dir)