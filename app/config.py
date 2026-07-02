from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg2://ledger:ledger@localhost:5432/partsledger"
    jwt_secret: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 12
    admin_email: str = "admin@example.com"
    admin_password: str = "changeme"
    upload_dir: str = "uploads"

    class Config:
        env_file = ".env"


settings = Settings()
