"""SQLite connection management and database initialization."""

from contextlib import contextmanager
from pathlib import Path
import sqlite3
from typing import Iterator


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATABASE_PATH = PROJECT_ROOT / "food_delivery.db"


@contextmanager
def connect_database(
    database_path: str | Path = DEFAULT_DATABASE_PATH,
) -> Iterator[sqlite3.Connection]:
    """Open a configured SQLite connection and always close it on exit."""
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
    finally:
        connection.close()


def initialize_database(
    database_path: str | Path = DEFAULT_DATABASE_PATH,
    *,
    seed_if_empty: bool = True,
) -> None:
    """Create the schema, then load demo data into a new/empty database."""
    schema_path = PROJECT_ROOT / "db" / "schema.sql"
    seed_path = PROJECT_ROOT / "db" / "seed.sql"

    with connect_database(database_path) as connection:
        connection.executescript(schema_path.read_text(encoding="utf-8"))
        store_count = connection.execute(
            "SELECT COUNT(*) FROM stores"
        ).fetchone()[0]
        if seed_if_empty and store_count == 0:
            connection.executescript(seed_path.read_text(encoding="utf-8"))

