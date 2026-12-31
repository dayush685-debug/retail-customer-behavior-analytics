"""Create the project's roles and database on an empty PostgreSQL server.

Usage: python scripts/create_database.py
Needs .env, plus DB_ADMIN_PASSWORD (from .env.admin or the environment).
Existing roles or databases are never changed; the script stops instead.
"""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg import sql

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    load_dotenv(ROOT / ".env")
    load_dotenv(ROOT / ".env.admin")
    database = sql.Identifier(os.environ["DB_NAME"])
    owner = sql.Identifier(os.environ["DB_OWNER_USER"])
    reader = sql.Identifier(os.environ["DB_READER_USER"])

    with psycopg.connect(
        host=os.environ["DB_HOST"], port=os.environ["DB_PORT"], dbname="postgres",
        user="postgres", password=os.environ["DB_ADMIN_PASSWORD"], autocommit=True,
    ) as connection:
        for role, setting in ((owner, "DB_OWNER_PASSWORD"), (reader, "DB_READER_PASSWORD")):
            connection.execute(
                sql.SQL("CREATE ROLE {} LOGIN PASSWORD {}").format(
                    role, sql.Literal(os.environ[setting])
                )
            )
        connection.execute(sql.SQL("CREATE DATABASE {} OWNER {}").format(database, owner))
        connection.execute(sql.SQL("REVOKE ALL ON DATABASE {} FROM PUBLIC").format(database))
        connection.execute(sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(database, reader))
        connection.execute(
            sql.SQL("ALTER ROLE {} SET default_transaction_read_only = on").format(reader)
        )
    print("Created the database and two roles")


if __name__ == "__main__":
    main()
