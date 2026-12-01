"""SQLite connection management and database initialization."""

from contextlib import contextmanager
from pathlib import Path
import sqlite3
from typing import Iterator


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATABASE_PATH = PROJECT_ROOT / "food_delivery.db"


def _migrate_reviews(connection: sqlite3.Connection) -> None:
    """Rebuild the old one-review-per-store table while retaining legacy rows."""
    columns = connection.execute("PRAGMA table_info(reviews)").fetchall()
    if not columns or "order_id" in {column["name"] for column in columns}:
        return

    try:
        connection.execute("BEGIN")
        connection.execute(
            """
            CREATE TABLE reviews_new (
                review_id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
                store_id VARCHAR(40) NOT NULL REFERENCES stores(store_id) ON DELETE CASCADE,
                order_id INTEGER UNIQUE REFERENCES orders(order_id) ON DELETE CASCADE,
                rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
                comment TEXT NOT NULL DEFAULT '',
                review_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.execute(
            """
            INSERT INTO reviews_new
                (review_id, customer_id, store_id, order_id, rating, comment, review_date)
            SELECT review_id, customer_id, store_id, NULL, rating, comment, review_date
            FROM reviews
            """
        )
        connection.execute("DROP TABLE reviews")
        connection.execute("ALTER TABLE reviews_new RENAME TO reviews")
        connection.commit()
    except Exception:
        connection.rollback()
        raise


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
        _migrate_reviews(connection)
        connection.executescript(schema_path.read_text(encoding="utf-8"))
        store_count = connection.execute(
            "SELECT COUNT(*) FROM stores"
        ).fetchone()[0]
        if seed_if_empty and store_count == 0:
            connection.executescript(seed_path.read_text(encoding="utf-8"))


def reset_database(database_path: str | Path = DEFAULT_DATABASE_PATH) -> None:
    """Restore the database to the same clean schema and demo seed."""
    with connect_database(database_path) as connection:
        connection.execute("PRAGMA foreign_keys = OFF")
        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
            """
        ).fetchall()
        for table in tables:
            connection.execute(f'DROP TABLE IF EXISTS "{table["name"]}"')
        connection.execute("PRAGMA foreign_keys = ON")

    initialize_database(database_path)

