from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application Settings
    APP_NAME: str = "Let's Travel India AI"
    APP_VERSION: str = "0.1.0"
    API_V1_PREFIX: str = "/api/v1"

    # Environment Settings
    ENVIRONMENT: str = "development"
    DEBUG: bool = False

    # Database Settings
    DATABASE_URL: str = ""
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Hugging Face cache settings
    HF_HOME: str = ""
    HF_HUB_CACHE: str = ""

    # Ollama Settings
    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "llama3.2:latest"

    # Groq Settings
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "openai/gpt-oss-20b"

    # Azure AI Foundry Settings
    AZURE_AI_FOUNDRY_BASE_URL: str = ""
    AZURE_AI_FOUNDRY_API_KEY: str = ""
    AZURE_AI_FOUNDRY_MODEL: str = "gpt-4.1-mini"

    # JWT Authentication Settings
    JWT_SECRET_KEY: str = ""
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    @model_validator(mode="after")
    def validate_production_settings(self):
        if self.ENVIRONMENT.lower() == "production":
            if not self.DATABASE_URL.strip():
                raise ValueError("DATABASE_URL is required in production.")

            if len(self.JWT_SECRET_KEY) < 32:
                raise ValueError("JWT_SECRET_KEY must contain at least 32 characters.")

            if self.JWT_SECRET_KEY == "replace_with_a_secure_random_secret":
                raise ValueError("Replace the placeholder JWT secret.")

            if self.DEBUG:
                raise ValueError("DEBUG must be False in production.")

            if self.JWT_ALGORITHM != "HS256":
                raise ValueError("Only HS256 is allowed for JWT authentication.")

        return self

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


settings = Settings()
