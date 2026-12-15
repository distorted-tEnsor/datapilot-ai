"""
Central configuration for DataPilot AI.

All settings are read from environment variables (loaded from `.env`), so no
credentials or environment-specific values are hard-coded in the source.
"""

import os

from dotenv import load_dotenv

load_dotenv()


def get_db_config() -> dict:
    """
    Returns PostgreSQL connection details from environment variables.

    Supports both the original lower-case keys (host, port, user, password,
    database) and the conventional upper-case POSTGRES_* keys.
    """
    def _env(*names, default=None):
        for name in names:
            value = os.environ.get(name)
            if value:
                return value
        if default is None:
            raise KeyError(
                f"Missing required environment variable: one of {', '.join(names)}"
            )
        return default

    return {
        "host": _env("POSTGRES_HOST", "host", default="localhost"),
        "port": int(_env("POSTGRES_PORT", "port", default="5432")),
        "user": _env("POSTGRES_USER", "user"),
        "password": _env("POSTGRES_PASSWORD", "password"),
        "dbname": _env("POSTGRES_DB", "database"),
    }


# Database schema the SQL agent is allowed to read
DB_SCHEMA = os.environ.get("DB_SCHEMA", "public")

# Hard limit on how long a single SQL query may run (milliseconds)
SQL_STATEMENT_TIMEOUT_MS = int(os.environ.get("SQL_STATEMENT_TIMEOUT_MS", "30000"))

# Hard limit on how long LLM-generated Pandas code may run (seconds)
CODE_EXECUTION_TIMEOUT_SEC = int(os.environ.get("CODE_EXECUTION_TIMEOUT_SEC", "120"))

# Timeout for outbound API calls made by the ETL agent (seconds)
HTTP_TIMEOUT_SEC = int(os.environ.get("HTTP_TIMEOUT_SEC", "30"))

# ---------------- LLM (100% free options) ----------------
# "groq"   -> GroqCloud free tier (free API key, no credit card): https://console.groq.com/keys
# "ollama" -> runs open-source models locally on your machine, no key or internet needed
LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "groq").lower()

# Groq model per complexity tier (all are free-tier production models)
LLM_MODEL_LOW = os.environ.get("LLM_MODEL_LOW", "openai/gpt-oss-20b")            # rewrite question, final answer
LLM_MODEL_MEDIUM = os.environ.get("LLM_MODEL_MEDIUM", "openai/gpt-oss-120b")      # SQL generation, SQL judge
LLM_MODEL_HIGH = os.environ.get("LLM_MODEL_HIGH", "openai/gpt-oss-120b")          # complex Pandas code
LLM_MODEL_AGENT = os.environ.get("LLM_MODEL_AGENT", "openai/gpt-oss-120b")        # router + ETL tool calling

# Local model used for every tier when LLM_PROVIDER=ollama
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.1:8b")
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")

LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
