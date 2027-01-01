import contextlib
import io
import unittest
from unittest.mock import patch

from src import cli


class CliNavigationTests(unittest.TestCase):
    def test_role_navigation_and_store_choices_use_clean_numbers(self) -> None:
        inputs = iter(["4", "1", "0"])
        events = []

        with (
            patch.object(
                cli,
                "_show_page_separator",
                side_effect=lambda: events.append("separator"),
            ),
            patch.object(cli, "analytics_menu", side_effect=lambda: events.append("analytics")),
            patch.object(cli, "customer_menu", side_effect=lambda: events.append("customer")),
            patch("builtins.input", side_effect=lambda _prompt="": next(inputs)),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            cli.run_cli()

        self.assertEqual(
            events,
            [
                "separator", "separator", "analytics",
                "separator", "separator", "customer", "separator",
            ],
        )

    def test_store_selection_uses_displayed_number_not_database_id(self) -> None:
        stores = [
            {"store_id": "internal-store-a", "name": "First Store"},
            {"store_id": "internal-store-b", "name": "Second Store"},
        ]
        store_inputs = iter(["invalid", "3", "2"])
        store_output = io.StringIO()
        with (
            patch(
                "builtins.input",
                side_effect=lambda _prompt="": next(store_inputs),
            ),
            contextlib.redirect_stdout(store_output),
        ):
            selected_store = cli._choose_indexed_row(
                stores,
                "Choose a store number: ",
                [("Name", "name")],
                choice_label="#",
            )

        self.assertIs(selected_store, stores[1])
        self.assertIn("| #", store_output.getvalue())
        self.assertNotIn("internal-store", store_output.getvalue())
        self.assertIn("Enter a listed number", store_output.getvalue())
        self.assertIn("Choose one of the listed numbers (1, 2)", store_output.getvalue())


if __name__ == "__main__":
    unittest.main()
