import os

from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
MODEL_ID = os.getenv("CLAUDE_MODEL_ID", "claude-opus-5")
DB_PATH = os.getenv("DB_PATH", "data/screening.db")
