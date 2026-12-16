import contextlib
import io
import os
import unittest
from unittest.mock import patch

from src import cli


class CliNavigationTests(unittest.TestCase):
    def test_page_advance_scrolls_instead_of_erasing_terminal_history(self) -> None:
        class InteractiveOutput(io.StringIO):
            def isatty(self) -> bool:
                return True

        output = InteractiveOutput()
        with (
            patch("src.cli.sys.stdout", output),
            patch(
                "src.cli.shutil.get_terminal_size",
                return_value=os.terminal_size((80, 4)),
            ),
        ):
            cli._advance_terminal_page()

        self.assertEqual(output.getvalue(), "\n" * 4 + "\033[H")

    def test_role_transitions_advance_the_terminal_page(self) -> None:
        inputs = iter(["4", "1", "0"])
        events = []

        with (
            patch.object(
                cli,
                "_advance_terminal_page",
                side_effect=lambda: events.append("advance"),
            ),
            patch.object(cli, "analytics_menu", side_effect=lambda: events.append("analytics")),
            patch.object(cli, "customer_menu", side_effect=lambda: events.append("customer")),
            patch("builtins.input", side_effect=lambda _prompt="": next(inputs)),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            cli.run_cli()

        self.assertEqual(
            events,
            ["advance", "analytics", "advance", "advance", "customer", "advance"],
        )


if __name__ == "__main__":
    unittest.main()
