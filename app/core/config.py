import os
from pathlib import Path

from dotenv import load_dotenv


_ENV_LOADED = False


def _load_env() -> None:
    global _ENV_LOADED
    if _ENV_LOADED:
        return

    root_dir = Path(__file__).resolve().parents[2]
    env_path = root_dir / ".env"
    load_dotenv(env_path)
    _ENV_LOADED = True


_load_env()


def get_groq_api_key() -> str | None:
    return os.getenv("GROQ_API_KEY")


# Database Configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./app.db"
)

# Stripe Configuration
STRIPE_API_KEY = os.getenv("STRIPE_API_KEY", "sk_test_placeholder")

# JWT Secret
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")

# Environment
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
DEBUG = ENVIRONMENT == "development"
