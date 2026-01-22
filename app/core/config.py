"""Application configuration using Pydantic Settings"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # LLM Configuration
    groq_api_key: str
    model_name: str = "llama-3.1-70b-versatile"
    temperature: float = 0.7
    max_tokens: int = 2000
    
    # LangSmith Configuration (Optional)
    langchain_tracing_v2: bool = False
    langchain_api_key: Optional[str] = None
    langchain_project: str = "sales-outreach-agent"
    
    # Application Settings
    debug: bool = False
    log_level: str = "INFO"
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_prefix: str = "/api/v1"
    
    # Streamlit Configuration
    streamlit_port: int = 8501
    
    # Agent Configuration
    max_retries: int = 3
    timeout_seconds: int = 30
    
    # Scoring Configuration
    min_lead_score: float = 0.0
    max_lead_score: float = 10.0
    high_quality_threshold: float = 7.5
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    def setup_langsmith(self) -> None:
        """Configure LangSmith tracing if enabled"""
        if self.langchain_tracing_v2 and self.langchain_api_key:
            os.environ["LANGCHAIN_TRACING_V2"] = "true"
            os.environ["LANGCHAIN_API_KEY"] = self.langchain_api_key
            os.environ["LANGCHAIN_PROJECT"] = self.langchain_project


# Global settings instance
settings = Settings()

# Setup LangSmith if configured
settings.setup_langsmith()