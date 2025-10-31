from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # --- TrueLayer ---
    TRUELAYER_CLIENT_ID: str
    TRUELAYER_CLIENT_SECRET: str
    TRUELAYER_REDIRECT_URI: str
    TRUELAYER_BASE_AUTH_URL: str
    TRUELAYER_BASE_API_URL: str
    TRUELAYER_ACCOUNTS_PATH: str = "/data/v1/accounts"
    TRUELAYER_TRANSACTIONS_PATH: str = "/data/v1/transactions"

    # --- Yodlee ---
    YODLEE_BASE_URL: str
    YODLEE_CLIENT_ID: str
    YODLEE_CLIENT_SECRET: str
    YODLEE_API_KEY: Optional[str] = None
    YODLEE_AUTH_PATH: str = "/auth/token"
    YODLEE_ACCOUNTS_PATH: str = "/accounts"
    YODLEE_TRANSACTIONS_PATH: str = "/transactions"

    # --- DB / Infra ---
    DATABASE_URL: str
    REDIS_URL: str

    # --- Encryption / Vault ---
    VAULT_ADDR: Optional[str] = None
    VAULT_TOKEN: Optional[str] = None
    ENCRYPTION_MASTER_KEY_ID: Optional[str] = None

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
