from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # App
    APP_NAME: str = "UGC AI Platform"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "sqlite:///./ugc_app.db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # AI APIs
    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    REPLICATE_API_TOKEN: str = ""
    HEYGEN_API_KEY: str = ""
    RUNWAY_API_KEY: str = ""

    # Storage
    S3_BUCKET_NAME: str = "ugc-app-assets"
    S3_REGION: str = "us-east-1"
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
