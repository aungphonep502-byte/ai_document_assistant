import os

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database settings
DATABASE_URL = os.getenv("DATABASE_URL")

# Security settings
SECRET_KEY = os.getenv("SECRET_KEY")

ALGORITHM = os.getenv("ALGORITHM", "HS256")

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30)
)

# OpenAI settings
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Selects the model that generates answers
OPENAI_CHAT_MODEL = os.getenv(
    "OPENAI_CHAT_MODEL", "gpt-4o-mini"
)

# Selects the model that converts PDF text into vector
OPENAI_EMBEDDING_MODEL = os.getenv(
    "OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"
)