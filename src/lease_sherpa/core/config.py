"""
Core configuration settings for Lease Sherpa application.
"""

import os
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings(BaseModel):
    """Application settings with environment variable support."""
    
    # API Settings
    openai_api_key: str = Field(..., description="OpenAI API key")
    model_name: str = Field(default="gpt-4o", description="AI model to use")
    
    # Application Settings
    app_name: str = "Lease Sherpa"
    version: str = "0.1.0"
    debug: bool = Field(default=False, description="Enable debug mode")
    
    # Database Settings
    vector_db_path: str = Field(default="./data/vector_db", description="Vector database path")
    vector_db_collection: str = "lease_documents"
    
    # Document Processing
    max_file_size_mb: int = Field(default=50, description="Maximum file size in MB")
    chunk_size: int = Field(default=1000, description="Text chunk size")
    chunk_overlap: int = Field(default=200, description="Text chunk overlap")
    ocr_enabled: bool = Field(default=False, description="Enable OCR fallback for scanned PDFs")
    ocr_language: str = Field(default="eng", description="OCR language code")

    # Trust / data-source controls
    allow_mock_legislation_data: bool = Field(
        default=False,
        description="Allow fallback mock legal datasets when live retrieval fails",
    )
    
    # External APIs
    gov_uk_api_base: str = "https://www.gov.uk"
    legislation_gov_api: str = "https://www.legislation.gov.uk"
    
    # Letter Generation
    letter_templates_path: str = "./data/templates"
    output_path: str = "./output"
    
    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(
        default="INFO", description="Log level"
    )
    log_file: str = Field(default="lease_sherpa.log", description="Log file name")
    
    # Staircasing Calculations
    default_valuation_fee: float = 150.0
    default_admin_fee: float = 200.0

    def __init__(self, **kwargs):
        # Load from environment variables
        env_values = {}
        
        # Map environment variables to settings
        env_mappings = {
            'OPENAI_API_KEY': 'openai_api_key',
            'MODEL_NAME': 'model_name',
            'DEBUG': 'debug',
            'LOG_LEVEL': 'log_level',
            'VECTOR_DB_PATH': 'vector_db_path',
            'CHUNK_SIZE': 'chunk_size',
            'CHUNK_OVERLAP': 'chunk_overlap',
            'MAX_FILE_SIZE_MB': 'max_file_size_mb',
            'LETTER_TEMPLATES_PATH': 'letter_templates_path',
            'OUTPUT_PATH': 'output_path',
            'OCR_ENABLED': 'ocr_enabled',
            'OCR_LANGUAGE': 'ocr_language',
            'ALLOW_MOCK_LEGISLATION_DATA': 'allow_mock_legislation_data'
        }
        
        for env_var, setting_name in env_mappings.items():
            env_value = os.getenv(env_var)
            if env_value is not None:
                # Convert string values to appropriate types
                if setting_name in ['debug', 'ocr_enabled', 'allow_mock_legislation_data']:
                    env_values[setting_name] = env_value.lower() in ('true', '1', 'yes', 'on')
                elif setting_name in ['chunk_size', 'chunk_overlap', 'max_file_size_mb']:
                    env_values[setting_name] = int(env_value)
                elif setting_name in ['default_valuation_fee', 'default_admin_fee']:
                    env_values[setting_name] = float(env_value)
                else:
                    env_values[setting_name] = env_value
        
        # Merge with provided kwargs (kwargs take precedence)
        final_values = {**env_values, **kwargs}
        
        super().__init__(**final_values)
        
        # Ensure directories exist
        Path(self.vector_db_path).mkdir(parents=True, exist_ok=True)
        Path(self.letter_templates_path).mkdir(parents=True, exist_ok=True)
        Path(self.output_path).mkdir(parents=True, exist_ok=True)
    
    def validate_for_ai_operations(self):
        """Validate settings specifically for AI operations that require API key."""
        if not self.openai_api_key or self.openai_api_key == "not_configured":
            raise ValueError(
                "❌ OpenAI API key is required but not configured.\n\n"
                "Please set your API key using one of these methods:\n"
                "1. Environment variable: export OPENAI_API_KEY='your-key-here'\n"
                "2. Create .env file with: OPENAI_API_KEY=your-key-here\n\n"
                "Get your API key from: https://platform.openai.com/api-keys"
            )


# Global settings instance
def _create_settings():
    """Create settings instance, allowing import without API key validation."""
    try:
        return Settings()
    except Exception:
        # Return with placeholder for development/testing
        return Settings(openai_api_key="not_configured")

settings = _create_settings()