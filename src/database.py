"""Database connections and named SQL queries."""

import os
import re
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import Engine, create_engine
from sqlalchemy.engine import URL

ROOT = Path(__file__).resolve().parents[1]


def get_engine(role: str) -> Engine:
    """Connect as 'owner' (loading) or 'reader' (analysis) using .env settings."""
    if role not in {"owner", "reader"}:
        raise ValueError(f"Unknown role: {role}")
    load_dotenv(ROOT / ".env")
    names = {
        "host": "DB_HOST", "port": "DB_PORT", "database": "DB_NAME",
        "username": f"DB_{role.upper()}_USER",
        "password": f"DB_{role.upper()}_PASSWORD",
    }
    missing = [name for name in names.values() if not os.getenv(name)]
    if missing:
        raise RuntimeError(f"Missing settings: {missing}. See .env.example.")
    settings = {key: os.environ[name] for key, name in names.items()}
    # URL.create escapes special characters in the password safely.
    url = URL.create("postgresql+psycopg", **(settings | {"port": int(settings["port"])}))
    return create_engine(url, connect_args={"connect_timeout": 5})


def read_named_queries(path: Path) -> dict[str, str]:
    """Split a SQL file on its '-- name: ...' markers."""
    parts = re.split(r"^-- name: (\w+)\s*$", path.read_text(encoding="utf-8"), flags=re.M)
    # Keep the text before each query's final semicolon.
    return {
        name: body.rpartition(";")[0].strip()
        for name, body in zip(parts[1::2], parts[2::2], strict=True)
    }
