"""
Core Configuration Module
Pydantic Settings로 환경변수 관리 및 validation
"""
from typing import List
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
import json


class Settings(BaseSettings):
    """Application Settings with Environment Variable Support"""

    # OpenAI Configuration
    openai_api_key: str = Field(..., alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4-turbo-preview", alias="OPENAI_MODEL")
    openai_embedding_model: str = Field(
        default="text-embedding-3-large",
        alias="OPENAI_EMBEDDING_MODEL"
    )

    # Application Settings
    app_name: str = Field(default="이래가꼬 정부지원 챗봇", alias="APP_NAME")
    app_version: str = Field(default="1.0.0", alias="APP_VERSION")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    debug: bool = Field(default=True, alias="DEBUG")

    # API Configuration
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    api_reload: bool = Field(default=True, alias="API_RELOAD")

    # CORS Settings
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:5173"],
        alias="CORS_ORIGINS"
    )

    # Vector Store Configuration
    vector_store_type: str = Field(default="chroma", alias="VECTOR_STORE_TYPE")
    vector_store_path: str = Field(
        default="./data/vector_store",
        alias="VECTOR_STORE_PATH"
    )
    chunk_size: int = Field(default=1000, alias="CHUNK_SIZE")
    chunk_overlap: int = Field(default=200, alias="CHUNK_OVERLAP")

    # RAG Configuration
    retrieval_top_k: int = Field(default=5, alias="RETRIEVAL_TOP_K")
    retrieval_score_threshold: float = Field(
        default=0.7,
        alias="RETRIEVAL_SCORE_THRESHOLD"
    )
    max_context_length: int = Field(default=4000, alias="MAX_CONTEXT_LENGTH")

    # Logging
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_file: str = Field(default="./logs/app.log", alias="LOG_FILE")

    # Security
    secret_key: str = Field(..., alias="SECRET_KEY")
    access_token_expire_minutes: int = Field(
        default=30,
        alias="ACCESS_TOKEN_EXPIRE_MINUTES"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS origins from JSON string or list"""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return [origin.strip() for origin in v.split(",")]
        return v

    @field_validator("openai_api_key", "secret_key")
    @classmethod
    def validate_secrets(cls, v, info):
        """Validate that secrets are not default values"""
        if not v or v.startswith("your_") or v.startswith("please_change"):
            raise ValueError(
                f"{info.field_name} must be set to a valid value"
            )
        return v

    @property
    def is_production(self) -> bool:
        """Check if running in production environment"""
        return self.environment.lower() == "production"

    @property
    def pdf_directory(self) -> str:
        """Get PDF files directory path"""
        return "./data/pdfs"


# Singleton instance
settings = Settings()


# Validation on import
if __name__ != "__main__":
    print(f"✅ Configuration loaded: {settings.app_name} v{settings.app_version}")
    print(f"🌍 Environment: {settings.environment}")
    print(f"🤖 OpenAI Model: {settings.openai_model}")
