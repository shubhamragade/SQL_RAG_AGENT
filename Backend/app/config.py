from pydantic_settings import BaseSettings
from typing import List, Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Environment
    environment: str = "development"
    
    # Azure OpenAI Configuration
    azure_openai_endpoint: str
    azure_openai_api_key: str
    azure_openai_deployment: str
    azure_openai_api_version: str = "2025-04-01-preview"

    # OpenAI Configuration (Standard)
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o-mini"
    
    
    # MySQL Configuration
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_db: str = "ai_tooling"
    mysql_user: str = "root"
    mysql_password: str = "Shubham@123"
    
    # FAISS Configuration
    faiss_index_path: str = "./data/faiss_index"
    documents_path: str = "./data/documents"
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins into a list."""
        if self.environment == "development":
            return ["*"]
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    @property
    def database_url(self) -> str:
        """Construct MySQL connection URL for SQLAlchemy if needed."""
        # Note: mysql-connector doesn't use this standard URL usually, but for consistency
        return (
            f"mysql+mysqlconnector://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_db}"
        )
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
