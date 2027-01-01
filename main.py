"""Initialize the database and start the food delivery application."""

import argparse
from pathlib import Path

from src.cli import run_cli
from src.database import initialize_database


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the food delivery application.")
    parser.add_argument(
        "--local",
        action="store_true",
        help="use a local SQLite database instead of Turso",
    )
    parser.add_argument(
        "--db-path",
        type=Path,
        help="local SQLite database path (requires --local; default: local-demo.db)",
    )
    args = parser.parse_args()
    if args.db_path is not None and not args.local:
        parser.error("--db-path can only be used with --local")
    database_path = None
    if args.local:
        database_path = args.db_path or Path("local-demo.db")
    initialize_database(database_path)
    run_cli(database_path)


if __name__ == "__main__":
    main()
