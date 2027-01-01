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

    def _store_menu(self, store_id: str) -> list[dict[str, Any]]:
        return services.get_store_menu_with_extras(store_id, self.database_path)

    @staticmethod
    def _product_number(
        menu: list[dict[str, Any]], product_id: int
    ) -> int:
        return next(
            number
            for number, product in enumerate(menu, start=1)
            if product["product_id"] == product_id
        )

    @staticmethod
    def _extra_numbers(
        menu: list[dict[str, Any]], product_id: int, extra_ids: list[int]
    ) -> list[int]:
        product = next(
            product for product in menu if product["product_id"] == product_id
        )
        return [
            next(
                number
                for number, extra in enumerate(product["extras"], start=1)
                if extra["extra_id"] == extra_id
            )
            for extra_id in extra_ids
        ]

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

        table_output = io.StringIO()
        with contextlib.redirect_stdout(table_output):
            cli._show_rows(
                [{
                    "total_amount": 22.41999999999998,
                    "average_rating": 4.666666666666667,
                    "average_delivery_minutes": 8.0,
                }],
                [
                    ("Total", "total_amount"),
                    ("Avg rating", "average_rating"),
                    ("Avg minutes", "average_delivery_minutes"),
                ],
            )
        self.assertIn("22.42", table_output.getvalue())
        self.assertNotIn("22.419999", table_output.getvalue())
        self.assertIn("4.67", table_output.getvalue())
        self.assertIn("8", table_output.getvalue())
        self.assertNotIn("8.00", table_output.getvalue())

    def test_extras_apply_only_to_the_requested_quantity(self) -> None:
        store_id = "CHAIN01_PATRA_01"
        menu = self._store_menu(store_id)
        product_number = self._product_number(menu, 3)
        extra_numbers = self._extra_numbers(menu, 3, [1, 3])
        inputs = iter([
            "not a number", "99", str(product_number), "5", "x",
            f"{extra_numbers[0]},{extra_numbers[0]}", "99",
            ",".join(map(str, extra_numbers)), "2", "", "",
        ])
        prompts = []
        output = io.StringIO()

        with (
            patch(
                "builtins.input",
                side_effect=lambda prompt="": prompts.append(prompt) or next(inputs),
            ),
            contextlib.redirect_stdout(output),
        ):
            cli._show_customer_product_menu(menu)
            items = cli._collect_order_items(menu)

        self.assertIn(
            "How many of the remaining 5 servings should include "
            "Extra mozzarella, Mushrooms? (1-5): ",
            prompts,
        )
        self.assertIn(
            "Extras for the remaining 3 servings "
            "(numbers separated by commas; Enter when done): ",
            prompts,
        )
        self.assertIn("| #", output.getvalue())
        self.assertIn("Discount", output.getvalue())
        self.assertIn("available", output.getvalue())
        self.assertIn("Extras", output.getvalue())
        self.assertNotIn("Product ID", output.getvalue())
        self.assertNotIn("Extra ID", output.getvalue())
        self.assertIn("Enter a whole product number", output.getvalue())
        self.assertIn("Choose a product number from 1 to", output.getvalue())
        self.assertIn("Enter extra numbers separated by commas", output.getvalue())
        self.assertIn("Choose each extra number only once.", output.getvalue())
        self.assertIn("Choose extras from the list:", output.getvalue())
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

        single_inputs = iter([
            str(product_number), "1", str(extra_numbers[0]), "",
        ])
        single_prompts = []
        single_output = io.StringIO()
        with (
            patch(
                "builtins.input",
                side_effect=lambda prompt="": (
                    single_prompts.append(prompt) or next(single_inputs)
                ),
            ),
            contextlib.redirect_stdout(single_output),
        ):
            single_items = cli._collect_order_items(menu)

        self.assertEqual(
            single_items,
            [{"product_id": 3, "quantity": 1, "extra_ids": [1]}],
        )
        self.assertIn(
            "Extras (numbers separated by commas; Enter for none): ",
            single_prompts,
        )
        self.assertFalse(any(prompt.startswith("How many") for prompt in single_prompts))
        self.assertIn("Added 1 serving with Extra mozzarella.", single_output.getvalue())
        self.assertTrue(
            single_output.getvalue().endswith(
                "Added 1 serving with Extra mozzarella.\n\n"
            )
        )
        self.assertNotIn(
            "Choose extras and a quantity for each combination.",
            single_output.getvalue(),
        )

        order_id = self._place_order(store_id, items)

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
        store_id = "CHAIN01_PATRA_01"
        menu = self._store_menu(store_id)
        product_number = self._product_number(menu, 4)
        extra_numbers = self._extra_numbers(menu, 4, [1, 2])
        inputs = iter([
            str(product_number), "8", str(extra_numbers[0]), "2",
            str(extra_numbers[1]), "3", "", "",
        ])
        prompts = []
        output = io.StringIO()

        with (
            patch(
                "builtins.input",
                side_effect=lambda prompt="": prompts.append(prompt) or next(inputs),
            ),
            contextlib.redirect_stdout(output),
        ):
            items = cli._collect_order_items(menu)
        self.assertIn(
            "Extras for the remaining 6 servings "
            "(numbers separated by commas; Enter when done): ",
            prompts,
        )
        self.assertIn("Added 2 servings with Extra mozzarella.", output.getvalue())
        self.assertIn("Added 3 servings with Olives.", output.getvalue())
        self.assertEqual(len(items), 6)
        order_id = self._place_order(store_id, items)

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
        store_id = "CHAIN03_PATRA_01"
        menu = self._store_menu(store_id)
        product_number = self._product_number(menu, 9)
        extra_numbers = {
            extra_id: number
            for extra_id, number in zip(
                [6, 5],
                self._extra_numbers(menu, 9, [6, 5]),
            )
        }
        inputs = iter([
            str(product_number), "4", "99",
            str(extra_numbers[6]), "1",
            str(extra_numbers[5]), "1",
            f"{extra_numbers[5]},{extra_numbers[6]}", "1",
            str(extra_numbers[6]), "",
        ])
        prompts = []
        output = io.StringIO()

        with (
            patch(
                "builtins.input",
                side_effect=lambda prompt="": prompts.append(prompt) or next(inputs),
            ),
            contextlib.redirect_stdout(output),
        ):
            items = cli._collect_order_items(menu)

        self.assertIn(
            "Extras for the remaining 4 servings "
            "(numbers separated by commas; Enter when done): ",
            prompts,
        )
        self.assertEqual(
            prompts.count(
                "Extras for the remaining 4 servings "
                "(numbers separated by commas; Enter when done): "
            ),
            2,
        )
        self.assertIn(
            "Choose extras from the list:",
            output.getvalue(),
        )
        self.assertNotIn(
            "How many of the remaining 1 serving should include",
            prompts,
        )
        self.assertIn("Added 1 serving with Boiled egg.", output.getvalue())
        self.assertEqual(
            items,
            [
                {"product_id": 9, "quantity": 1, "extra_ids": [6]},
                {"product_id": 9, "quantity": 1, "extra_ids": [5]},
                {"product_id": 9, "quantity": 1, "extra_ids": [5, 6]},
                {"product_id": 9, "quantity": 1, "extra_ids": [6]},
            ],
        )

        order_id = self._place_order(store_id, items)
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
            [(1, "6"), (1, "5"), (1, "5,6"), (1, "6")],
        )
        self.assertAlmostEqual(total, 60.0)


if __name__ == "__main__":
    unittest.main()
