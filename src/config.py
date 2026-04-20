from pydantic import EmailStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv


load_dotenv()


class Settings(BaseSettings):
    postgres_db: str
    postgres_user: str
    postgres_password: str
    postgres_host: str
    postgres_port: int

    admin_email: EmailStr
    admin_password: str

    user_email: EmailStr
    user_password: str

    secret_key: str
    token_expiration: int

    model_config = SettingsConfigDict(env_file=".env")

    def get_db_url(self):
        return (
            "postgresql+asyncpg"
            f"://{self.postgres_user}"
            f":{self.postgres_password}"
            f"@{self.postgres_host}"
            f":{self.postgres_port}"
            f"/{self.postgres_db}"
        )


settings = Settings()
