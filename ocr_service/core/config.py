from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MINIO_URL: str = "minio:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    INTERNAL_API_KEY: str = "super_secret_internal_key"

    class Config:
        env_file = ".env"

settings = Settings()
