"""Configuration loading from .env file and environment variables."""

import os
from typing import Dict, Optional


def load_env_file(env_path: str = ".env") -> Dict[str, str]:
    """Load key-value pairs from a .env file."""
    env: Dict[str, str] = {}
    if not os.path.exists(env_path):
        return env
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip()
    return env


def get_config(key: str, default: Optional[str] = None, env_path: str = ".env") -> str:
    """Get a config value from .env file, then os.environ, then default."""
    file_env = load_env_file(env_path)
    return file_env.get(key) or os.getenv(key) or default or ""


# Default config values
DEFAULT_SUBJECT_TEMPLATE = "Notification for {first_name}"
DEFAULT_BODY_TEMPLATE = (
    "Hi {first_name},\n\n"
    "This is a notification regarding your request.\n\n"
    "{custom_note}\n\n"
    "Best regards"
)

SMTP_DEFAULTS = {
    "SMTP_HOST": "smtp.example.com",
    "SMTP_PORT": "587",
    "SMTP_USERNAME": "",
    "SMTP_PASSWORD": "",
    "SENDER_EMAIL": "",
    "SENDER_NAME": "Your Name",
}
