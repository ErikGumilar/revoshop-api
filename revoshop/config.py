"""Configuration read from environment variables and the .env file."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent


def require_env(name):
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} is not set. Copy .env.example to .env and fill it in.")
    return value


def load_config():
    load_dotenv(BASE_DIR / ".env")
    return {
        "SECRET_KEY": require_env("SECRET_KEY"),
        "SQLALCHEMY_DATABASE_URI": require_env("DATABASE_URL"),
        # Reuse connections, replace dead ones, and leave room for busy moments.
        "SQLALCHEMY_ENGINE_OPTIONS": {
            "pool_pre_ping": True,
            "pool_size": 10,
            "max_overflow": 20,
        },
        "DEBUG": os.getenv("FLASK_DEBUG", "0") == "1",
    }
