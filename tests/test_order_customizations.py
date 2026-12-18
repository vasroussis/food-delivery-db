import contextlib
import io
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from typing import Any

from src import cli, services
from src.database import connect_database, initialize_database


class OrderCustomizationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "food_delivery.db"
        initialize_database(self.database_path)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def _place_order(self, store_id: str, items: list[dict[str, Any]]) -> int:
        customer = services.get_customer_by_username(
            "customer_1", self.database_path
        )
        address = services.get_customer_addresses(
            customer["customer_id"], self.database_path
        )[0]
        return services.place_order(
            customer["customer_id"],
            store_id,
            address["address_id"],
            items,
            "cash",
            database_path=self.database_path,
        )

    def test_payment_method_reprompts_for_invalid_or_blank_input(self) -> None:
        answers = iter(["caash", " CARD "])
        prompts = []
        output = io.StringIO()

        with (
            patch(
                "builtins.input",
                side_effect=lambda prompt="": prompts.append(prompt) or next(answers),
            ),
            contextlib.redirect_stdout(output),
        ):
            payment_method = cli._read_payment_method()

        self.assertEqual(payment_method, "card")
        self.assertEqual(
            prompts,
            [
                "Payment method (cash/card; press Enter or 0 to return to customer menu): "
            ] * 2,
        )
        self.assertEqual(output.getvalue(), "")

    def test_blank_or_zero_payment_method_returns_to_customer_menu(self) -> None:
        prompt = (
            "Payment method (cash/card; press Enter or 0 to return to customer menu): "
        )
        for answer in ("", "0"):
            with self.subTest(answer=answer), patch(
                "builtins.input",
                side_effect=lambda _prompt="", answer=answer: answer,
            ) as input_mock:
                payment_method = cli._read_payment_method()

            self.assertIsNone(payment_method)
            input_mock.assert_called_once_with(prompt)

    def test_order_below_minimum_is_rejected_without_inserting_rows(self) -> None:
        customer = services.get_customer_by_username(
            "customer_1", self.database_path
        )
        address = services.get_customer_addresses(
            customer["customer_id"], self.database_path
        )[0]
        tables = ("orders", "order_lines", "order_line_extras", "payments", "deliveries")
        with connect_database(self.database_path) as connection:
            before = {
                table: connection.execute(
                    f"SELECT COUNT(*) AS count FROM {table}"
                ).fetchone()["count"]
                for table in tables
            }

        with self.assertRaisesRegex(ValueError, "minimum.*8\\.00"):
            services.place_order(
                customer["customer_id"],
                "CHAIN01_PATRA_01",
                address["address_id"],
                [{"product_id": 4, "quantity": 1, "extra_ids": []}],
                "cash",
                database_path=self.database_path,
            )

        with connect_database(self.database_path) as connection:
            after = {
                table: connection.execute(
                    f"SELECT COUNT(*) AS count FROM {table}"
                ).fetchone()["count"]
                for table in tables
            }
        self.assertEqual(after, before)

    def test_place_order_rolls_back_after_partial_insert_failure(self) -> None:
        customer = services.get_customer_by_username(
            "customer_1", self.database_path
        )
        address = services.get_customer_addresses(
            customer["customer_id"], self.database_path
        )[0]
        tables = (
            "orders",
            "order_lines",
            "order_line_extras",
            "payments",
            "deliveries",
        )
        with connect_database(self.database_path) as connection:
            connection.execute(
                """
                CREATE TRIGGER fail_payment_insert
                BEFORE INSERT ON payments
                BEGIN
                    SELECT RAISE(ABORT, 'injected payment failure');
                END
                """
            )
            before = {
                table: connection.execute(
                    f"SELECT COUNT(*) AS count FROM {table}"
                ).fetchone()["count"]
                for table in tables
            }

        with self.assertRaisesRegex(sqlite3.IntegrityError, "injected payment failure"):
            services.place_order(
                customer["customer_id"],
                "CHAIN01_PATRA_01",
                address["address_id"],
                [{"product_id": 1, "quantity": 1, "extra_ids": [1]}],
                "cash",
                database_path=self.database_path,
            )

        with connect_database(self.database_path) as connection:
            after = {
                table: connection.execute(
                    f"SELECT COUNT(*) AS count FROM {table}"
                ).fetchone()["count"]
                for table in tables
            }
        self.assertEqual(after, before)

    def test_discounted_price_and_quantity_extras_are_snapshotted_in_total(self) -> None:
        order_id = self._place_order(
            "CHAIN01_PATRA_01",
            [{"product_id": 2, "quantity": 2, "extra_ids": [1]}],
        )

        with connect_database(self.database_path) as connection:
            line = connection.execute(
                """
                SELECT quantity, unit_price_snapshot
                FROM order_lines
                WHERE order_id = ?
                """,
                (order_id,),
            ).fetchone()
            extra = connection.execute(
                """
                SELECT extra_price_snapshot
                FROM order_line_extras AS ole
                JOIN order_lines AS ol ON ol.line_id = ole.line_id
                WHERE ol.order_id = ?
                """,
                (order_id,),
            ).fetchone()
            total = connection.execute(
                "SELECT total_amount FROM orders WHERE order_id = ?",
                (order_id,),
            ).fetchone()["total_amount"]

        self.assertEqual(line["quantity"], 2)
        self.assertAlmostEqual(line["unit_price_snapshot"], 9.98)
        self.assertAlmostEqual(extra["extra_price_snapshot"], 2.00)
        self.assertAlmostEqual(total, 24.96)

    def test_extras_apply_only_to_the_requested_quantity(self) -> None:
        inputs = iter(["3", "5", "1,3", "2", "", ""])
        prompts = []
        output = io.StringIO()
        get_product_extras = services.get_product_extras

        with (
            patch.object(
                cli.services,
                "get_product_extras",
                side_effect=lambda product_id: get_product_extras(
                    product_id, self.database_path
                ),
            ),
            patch(
                "builtins.input",
                side_effect=lambda prompt="": prompts.append(prompt) or next(inputs),
            ),
            contextlib.redirect_stdout(output),
        ):
            items = cli._collect_order_items()

        self.assertIn(
            "How many of the remaining 5 servings should include "
            "Extra mozzarella, Mushrooms? (1-5): ",
            prompts,
        )
        self.assertIn(
            "Extras for the remaining 3 servings "
            "(IDs separated by commas; Enter when done): ",
            prompts,
        )
        self.assertEqual(
            items,
            [
                {"product_id": 3, "quantity": 1, "extra_ids": [1, 3]},
                {"product_id": 3, "quantity": 1, "extra_ids": [1, 3]},
                {"product_id": 3, "quantity": 3, "extra_ids": []},
            ],
        )
        self.assertIn(
            "Added 2 servings with Extra mozzarella, Mushrooms.",
            output.getvalue(),
        )
        self.assertIn(
            "The remaining 3 servings will have no extras.",
            output.getvalue(),
        )

        order_id = self._place_order("CHAIN01_PATRA_01", items)

        with connect_database(self.database_path) as connection:
            order_lines = connection.execute(
                """
                SELECT ol.quantity, COUNT(ole.extra_id) AS extra_count
                FROM order_lines AS ol
                LEFT JOIN order_line_extras AS ole ON ole.line_id = ol.line_id
                WHERE ol.order_id = ?
                GROUP BY ol.line_id
                ORDER BY ol.line_id
                """,
                (order_id,),
            ).fetchall()
            total = connection.execute(
                "SELECT total_amount FROM orders WHERE order_id = ?",
                (order_id,),
            ).fetchone()["total_amount"]

        self.assertEqual(
            [(line["quantity"], line["extra_count"]) for line in order_lines],
            [(1, 2), (1, 2), (3, 0)],
        )
        self.assertAlmostEqual(total, 51.8)

    def test_multiple_customization_groups_for_one_product_quantity(self) -> None:
        inputs = iter(["4", "8", "1", "2", "2", "3", "", ""])
        prompts = []
        output = io.StringIO()
        get_product_extras = services.get_product_extras

        with (
            patch.object(
                cli.services,
                "get_product_extras",
                side_effect=lambda product_id: get_product_extras(
                    product_id, self.database_path
                ),
            ),
            patch(
                "builtins.input",
                side_effect=lambda prompt="": prompts.append(prompt) or next(inputs),
            ),
            contextlib.redirect_stdout(output),
        ):
            items = cli._collect_order_items()
        self.assertIn(
                "Extras for the remaining 6 servings "
                "(IDs separated by commas; Enter when done): ",
            prompts,
        )
        self.assertIn("Added 2 servings with Extra mozzarella.", output.getvalue())
        self.assertIn("Added 3 servings with Olives.", output.getvalue())
        self.assertEqual(len(items), 6)
        order_id = self._place_order("CHAIN01_PATRA_01", items)

        with connect_database(self.database_path) as connection:
            order_lines = connection.execute(
                """
                SELECT ol.quantity, GROUP_CONCAT(ole.extra_id) AS extras
                FROM order_lines AS ol
                LEFT JOIN order_line_extras AS ole ON ole.line_id = ol.line_id
                WHERE ol.order_id = ?
                GROUP BY ol.line_id
                ORDER BY ol.line_id
                """,
                (order_id,),
            ).fetchall()
            total = connection.execute(
                "SELECT total_amount FROM orders WHERE order_id = ?",
                (order_id,),
            ).fetchone()["total_amount"]

        self.assertEqual(
            [(line["quantity"], line["extras"]) for line in order_lines],
            [(1, "1"), (1, "1"), (1, "2"), (1, "2"), (1, "2"), (3, None)],
        )
        self.assertAlmostEqual(total, 67.25)

    def test_one_product_quantity_can_have_multiple_distinct_extra_sets(self) -> None:
        inputs = iter([
            "9", "4", "1,6", "6", "1", "5", "1", "5,6", "1", "", "",
        ])
        prompts = []
        output = io.StringIO()
        get_product_extras = services.get_product_extras

        with (
            patch.object(
                cli.services,
                "get_product_extras",
                side_effect=lambda product_id: get_product_extras(
                    product_id, self.database_path
                ),
            ),
            patch(
                "builtins.input",
                side_effect=lambda prompt="": prompts.append(prompt) or next(inputs),
            ),
            contextlib.redirect_stdout(output),
        ):
            items = cli._collect_order_items()

        self.assertIn(
            "Extras for the remaining 4 servings "
            "(IDs separated by commas; Enter when done): ",
            prompts,
        )
        self.assertEqual(
            prompts.count(
                "Extras for the remaining 4 servings "
                "(IDs separated by commas; Enter when done): "
            ),
            2,
        )
        self.assertIn(
            "Choose extras from the list: 6 (Boiled egg), 5 (Extra chicken).",
            output.getvalue(),
        )
        self.assertIn(
            "The remaining 1 serving will have no extras.",
            output.getvalue(),
        )
        self.assertEqual(
            items,
            [
                {"product_id": 9, "quantity": 1, "extra_ids": [6]},
                {"product_id": 9, "quantity": 1, "extra_ids": [5]},
                {"product_id": 9, "quantity": 1, "extra_ids": [5, 6]},
                {"product_id": 9, "quantity": 1, "extra_ids": []},
            ],
        )

        order_id = self._place_order("CHAIN03_PATRA_01", items)
        with connect_database(self.database_path) as connection:
            order_lines = connection.execute(
                """
                SELECT ol.quantity, GROUP_CONCAT(ole.extra_id) AS extras
                FROM order_lines AS ol
                LEFT JOIN order_line_extras AS ole ON ole.line_id = ol.line_id
                WHERE ol.order_id = ?
                GROUP BY ol.line_id
                ORDER BY ol.line_id
                """,
                (order_id,),
            ).fetchall()
            total = connection.execute(
                "SELECT total_amount FROM orders WHERE order_id = ?",
                (order_id,),
            ).fetchone()["total_amount"]

        self.assertEqual(
            [(line["quantity"], line["extras"]) for line in order_lines],
            [(1, "6"), (1, "5"), (1, "5,6"), (1, None)],
        )
        self.assertAlmostEqual(total, 59.0)


if __name__ == "__main__":
    unittest.main()
