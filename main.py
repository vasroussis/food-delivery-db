"""Initialize the demo database and start the terminal application."""

from src.cli import run_cli
from src.database import initialize_database


def main() -> None:
    initialize_database()
    run_cli()


if __name__ == "__main__":
    main()
