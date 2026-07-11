from pathlib import Path
from dotenv import load_dotenv
import os
import logging

logger = logging.getLogger(__name__)

# Resolve .env relative to this file so it works from any working directory
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")      # used by Whisper (direct OpenAI endpoint)
NEXTAUTH_SECRET = os.getenv("NEXTAUTH_SECRET")     # shared with frontend to verify JWTs
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/omniai")

# Comma-separated list of allowed CORS origins. In production set this to the
# deployed frontend URL (e.g. https://omniai.vercel.app). Defaults to local dev.
ALLOWED_ORIGINS = [
    o.strip() for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",") if o.strip()
]

if OPENROUTER_API_KEY:
    logger.info("OPENROUTER_API_KEY loaded successfully.")
else:
    logger.warning("OPENROUTER_API_KEY is not set — OpenRouter agent will not work.")

if OPENAI_API_KEY:
    logger.info("OPENAI_API_KEY loaded successfully.")
else:
    logger.warning("OPENAI_API_KEY is not set — Whisper transcription will not work.")

if NEXTAUTH_SECRET:
    logger.info("NEXTAUTH_SECRET loaded successfully.")
else:
    logger.warning("NEXTAUTH_SECRET is not set — all authenticated endpoints will reject requests.")