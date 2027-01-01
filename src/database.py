"""Turso connection management and database initialization."""

import argparse
from contextlib import closing, contextmanager
from pathlib import Path
import os
import sqlite3
from typing import Any, Generator

import libsql
from dotenv import load_dotenv

from .passwords import hash_password, is_password_hash


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATABASE_PATH = PROJECT_ROOT / "food_delivery.db"
DatabasePath = str | Path | None
DatabaseRow = sqlite3.Row | dict[str, Any]
MIGRATION_TABLES = (
    "stores",
    "customers",
    "categories",
    "extra_ingredients",
    "couriers",
    "addresses",
    "products",
    "product_extras",
    "orders",
    "order_lines",
    "payments",
    "deliveries",
    "reviews",
    "order_line_extras",
)
RESET_DROP_ORDER = (
    "order_line_extras",
    "reviews",
    "payments",
    "deliveries",
    "order_lines",
    "orders",
    "product_extras",
    "products",
    "addresses",
    "customers",
    "stores",
    "categories",
    "extra_ingredients",
    "couriers",
)

load_dotenv(PROJECT_ROOT / ".env")


class _LibSQLCursor:
    def __init__(self, cursor: libsql.Cursor) -> None:
        self._cursor = cursor

    @property
    def lastrowid(self) -> int | None:
        return self._cursor.lastrowid

    @property
    def rowcount(self) -> int:
        return self._cursor.rowcount

    def fetchone(self) -> DatabaseRow | None:
        row = self._cursor.fetchone()
        if row is None:
            return None
        return self._to_mapping(row)

    def fetchall(self) -> list[DatabaseRow]:
        return [self._to_mapping(row) for row in self._cursor.fetchall()]

    def _to_mapping(self, row: tuple[Any, ...]) -> dict[str, Any]:
        columns = self._cursor.description or ()
        return {column[0]: value for column, value in zip(columns, row)}


class _LibSQLConnection:
    def __init__(self, connection: libsql.Connection) -> None:
        self._connection = connection

    def execute(
        self, statement: str, parameters: tuple[Any, ...] = ()
    ) -> _LibSQLCursor:
        return _LibSQLCursor(self._connection.execute(statement, parameters))

    def commit(self) -> None:
        self._connection.commit()

    def rollback(self) -> None:
        self._connection.rollback()

    def close(self) -> None:
        self._connection.close()

    def __enter__(self) -> "_LibSQLConnection":
        return self

    def __exit__(
        self, exc_type: object, _exc_value: object, _traceback: object
    ) -> bool:
        if exc_type is None:
            self.commit()
        else:
            self.rollback()
        return False


DatabaseConnection = sqlite3.Connection | _LibSQLConnection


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
                customer_id INTEGER NOT NULL REFERENCES customers(customer_id)
                    ON DELETE RESTRICT ON UPDATE CASCADE,
                store_id VARCHAR(40) NOT NULL REFERENCES stores(store_id)
                    ON DELETE RESTRICT ON UPDATE CASCADE,
                order_id INTEGER UNIQUE REFERENCES orders(order_id)
                    ON DELETE CASCADE ON UPDATE CASCADE,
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


def _migrate_customer_usernames(connection: DatabaseConnection) -> None:
    """Add usernames to existing customer tables and fill legacy rows."""
    columns = connection.execute("PRAGMA table_info(customers)").fetchall()
    if not columns:
        return

    has_username = "username" in {column["name"] for column in columns}
    if not has_username:
        connection.execute("ALTER TABLE customers ADD COLUMN username TEXT")

    connection.execute(
        """
        UPDATE customers
        SET username = 'customer_' || customer_id
        WHERE username IS NULL OR TRIM(username) = ''
        """
    )
    if not has_username:
        connection.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_customers_username
            ON customers(username)
            """
        )


def _migrate_customer_passwords(connection: DatabaseConnection) -> None:
    """Hash passwords stored in plaintext by earlier versions."""
    customers = connection.execute(
        "SELECT customer_id, password FROM customers"
    ).fetchall()
    for customer in customers:
        password = customer["password"]
        if not is_password_hash(password):
            connection.execute(
                "UPDATE customers SET password = ? WHERE customer_id = ?",
                (hash_password(password), customer["customer_id"]),
            )


def _execute_script(connection: DatabaseConnection, script: str) -> None:
    """Run a SQLite script statement-by-statement, including trigger bodies."""
    statement = ""
    for line in script.splitlines():
        statement += line + "\n"
        if sqlite3.complete_statement(statement):
            if statement.strip():
                connection.execute(statement)
            statement = ""

    if statement.strip():
        if not sqlite3.complete_statement(statement + ";"):
            raise ValueError("SQL script ends with an incomplete statement.")
        connection.execute(statement)


@contextmanager
def connect_database(
    database_path: DatabasePath = None,
) -> Generator[DatabaseConnection, None, None]:
    """Open the shared Turso database, or an explicitly requested local SQLite file."""
    is_remote = database_path is None
    if is_remote:
        database_url = os.getenv("TURSO_DATABASE_URL")
        auth_token = os.getenv("TURSO_AUTH_TOKEN")
        if not database_url or not auth_token:
            raise RuntimeError(
                "Set TURSO_DATABASE_URL and TURSO_AUTH_TOKEN in your .env file."
            )
        connection = _LibSQLConnection(
            libsql.connect(database_url, auth_token=auth_token)
        )
    else:
        path = Path(database_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(path, timeout=10)

    try:
        if not is_remote:
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA journal_mode = WAL")
        connection.execute("PRAGMA foreign_keys = ON")
        yield connection
    finally:
        connection.close()


def _database_is_empty(connection: DatabaseConnection) -> bool:
    for table in MIGRATION_TABLES:
        if connection.execute(f'SELECT 1 FROM "{table}" LIMIT 1').fetchone():
            return False
    return True


def initialize_database(
    database_path: DatabasePath = None,
    *,
    seed_if_empty: bool = True,
) -> None:
    """Create missing tables and seed only when the entire database is empty."""
    schema_path = PROJECT_ROOT / "db" / "schema.sql"
    seed_path = PROJECT_ROOT / "db" / "seed.sql"

    with connect_database(database_path) as connection:
        if database_path is not None:
            _migrate_reviews(connection)
        _execute_script(connection, schema_path.read_text(encoding="utf-8"))
        _migrate_customer_usernames(connection)
        _migrate_customer_passwords(connection)
        connection.commit()
        if seed_if_empty and _database_is_empty(connection):
            connection.execute("BEGIN")
            try:
                _execute_script(connection, seed_path.read_text(encoding="utf-8"))
                _migrate_customer_passwords(connection)
                connection.commit()
            except Exception:
                connection.rollback()
                raise


def reset_database(database_path: DatabasePath = None) -> None:
    """Drop all application tables in dependency order and restore the seed data."""
    with connect_database(database_path) as connection:
        connection.commit()
        tables = {
            row["name"]
            for row in connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
                """
            ).fetchall()
        }
        ordered_tables = [
            table for table in RESET_DROP_ORDER if table in tables
        ]
        ordered_tables.extend(sorted(tables.difference(ordered_tables)))
        for table in ordered_tables:
            name = table.replace('"', '""')
            connection.execute(f'DROP TABLE IF EXISTS "{name}"')
        connection.commit()

    initialize_database(database_path)


def migrate_local_database(source_path: str | Path = DEFAULT_DATABASE_PATH) -> None:
    """Copy an existing local SQLite database into an empty Turso database."""
    source = Path(source_path)
    if not source.is_file():
        raise FileNotFoundError(f"Local database not found: {source}")

    schema_path = PROJECT_ROOT / "db" / "schema.sql"
    with closing(sqlite3.connect(source)) as local_connection:
        local_connection.row_factory = sqlite3.Row
        _migrate_reviews(local_connection)
        _migrate_customer_usernames(local_connection)
        _migrate_customer_passwords(local_connection)
        local_connection.commit()
        source_tables = {
            row["name"]
            for row in local_connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }

        with connect_database() as cloud_connection:
            _execute_script(
                cloud_connection, schema_path.read_text(encoding="utf-8")
            )
            cloud_connection.commit()
            if not _database_is_empty(cloud_connection):
                raise RuntimeError(
                    "Migration requires an empty Turso database; no rows were imported."
                )

            has_legacy_reviews = False
            if "reviews" in source_tables:
                has_legacy_reviews = local_connection.execute(
                    "SELECT 1 FROM reviews WHERE order_id IS NULL LIMIT 1"
                ).fetchone() is not None

            cloud_connection.execute("BEGIN")
            if has_legacy_reviews:
                cloud_connection.execute(
                    "DROP TRIGGER IF EXISTS reviews_require_delivered_order_before_insert"
                )

            for table in MIGRATION_TABLES:
                if table not in source_tables:
                    continue
                columns = [
                    row["name"]
                    for row in local_connection.execute(
                        f'PRAGMA table_info("{table}")'
                    )
                ]
                if not columns:
                    continue
                quoted_columns = ", ".join(
                    '"' + column.replace('"', '""') + '"' for column in columns
                )
                placeholders = ", ".join("?" for _ in columns)
                rows = local_connection.execute(f'SELECT * FROM "{table}"')
                for row in rows:
                    cloud_connection.execute(
                        f'INSERT INTO "{table}" ({quoted_columns}) '
                        f"VALUES ({placeholders})",
                        tuple(row[column] for column in columns),
                    )

            if has_legacy_reviews:
                _execute_script(
                    cloud_connection, schema_path.read_text(encoding="utf-8")
                )
            cloud_connection.commit()


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage the shared Turso database.")
    commands = parser.add_subparsers(dest="command", required=True)
    init_parser = commands.add_parser(
        "init", help="create schema and seed an empty database"
    )
    init_parser.add_argument(
        "--local",
        action="store_true",
        help="initialize a local SQLite database instead of Turso",
    )
    init_parser.add_argument(
        "--db-path",
        type=Path,
        help="local SQLite database path (requires --local; default: local-demo.db)",
    )
    commands.add_parser("reset", help="drop all shared data and restore seed data")
    migrate_parser = commands.add_parser(
        "migrate", help="import a local SQLite database into an empty cloud database"
    )
    migrate_parser.add_argument(
        "source", nargs="?", type=Path, default=DEFAULT_DATABASE_PATH
    )
    args = parser.parse_args()

    if args.command == "init":
        if args.db_path is not None and not args.local:
            parser.error("--db-path can only be used with init --local")
        database_path = None
        if args.local:
            database_path = args.db_path or Path("local-demo.db")
        initialize_database(database_path)
    elif args.command == "reset":
        reset_database()
    else:
        migrate_local_database(args.source)


if __name__ == "__main__":
    main()
