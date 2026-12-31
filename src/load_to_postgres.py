"""Load the cleaned CSV into PostgreSQL and prove that it arrived intact.

Usage: python src/load_to_postgres.py
Everything runs in one transaction. If any check fails, the previous contents of
the table are kept.
"""

import logging

import pandas as pd
from sqlalchemy import Connection, text

from database import ROOT, get_engine, read_named_queries
from run_pipeline import CLEAN_PATH

logger = logging.getLogger("load")


def count_differences(expected: pd.DataFrame, connection: Connection) -> int:
    """Compare every cell in the database with the DataFrame."""
    stored = pd.read_sql(text("SELECT * FROM customer ORDER BY customer_id"), connection)
    expected = expected.sort_values("customer_id").reset_index(drop=True)
    if list(stored.columns) != list(expected.columns) or len(stored) != len(expected):
        raise ValueError(f"Shape differs: {stored.shape} stored, {expected.shape} expected")
    return int((stored.astype(expected.dtypes) != expected).sum().sum())


def failed_checks(connection: Connection) -> list[str]:
    """Run validation_queries.sql and return the checks that failed."""
    sql = read_named_queries(ROOT / "sql" / "validation_queries.sql")["data_checks"]
    return [row.check_name for row in connection.execute(text(sql)) if row.failures != 0]


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    if not CLEAN_PATH.exists():
        raise FileNotFoundError("Run src/run_pipeline.py first.")
    df = pd.read_csv(CLEAN_PATH)

    with get_engine("owner").begin() as connection:
        connection.execute(text((ROOT / "sql" / "schema.sql").read_text(encoding="utf-8")))
        connection.execute(text("TRUNCATE customer"))
        df.to_sql("customer", connection, if_exists="append", index=False)
        differences = count_differences(df, connection)
        failed = failed_checks(connection)
        if differences or failed:
            raise ValueError(f"Load rolled back: {differences} cells differ; failed {failed}")
        connection.execute(text("ANALYZE customer"))  # Refresh planner statistics.
    logger.info("Loaded %s rows; every cell matches the CSV", f"{len(df):,}")


if __name__ == "__main__":
    main()
