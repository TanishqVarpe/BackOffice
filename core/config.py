"""Application paths and settings."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
]
GMAIL_CREDENTIALS_FILE = Path(os.getenv("GMAIL_CREDENTIALS_FILE", ROOT / "credentials.json"))
GMAIL_TOKEN_FILE = Path(os.getenv("GMAIL_TOKEN_FILE", ROOT / "token.json"))
GMAIL_QUERY = os.getenv("GMAIL_QUERY", "in:inbox is:unread")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free")
DATABASE_URL = os.getenv("DATABASE_URL", "")
