"""Configuration management for the application."""
import os
from typing import Optional
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings."""
    
    # OpenAI Configuration
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1/responses"
    openai_model: str = "gpt-4.1"
    llm_temperature: float = 0.2
    llm_max_tokens: int = 3000
    
    # JIRA Configuration
    jira_base_url: str = "https://nextgenhealthcare.atlassian.net"
    
    # Application Configuration
    app_name: str = "JIRA AI Testcase Generator"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # CORS Configuration
    cors_origins: list = ["http://localhost:5173", "http://localhost:3000"]
    
    # Cache Configuration
    cache_ttl: int = 3600  # 1 hour
    max_cache_size: int = 100  # Maximum number of cached items
    
    # Generation Configuration
    max_testcases: int = 80
    max_retries: int = 3
    
    # SSL Configuration (for corporate networks with SSL inspection)
    ssl_verify: bool = False  # Set to False to bypass SSL verification
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
