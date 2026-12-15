from contextlib import contextmanager
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from typing import Any

from src import services
from src.database import connect_database, initialize_database, reset_database


class ServiceQueryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "food_delivery.db"
        initialize_database(self.database_path)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def _place_sample_order(self) -> int:
        customer = services.get_customer_by_username(
            "customer_1", self.database_path
        )
        address = services.get_customer_addresses(
            customer["customer_id"], self.database_path
        )[0]
        return services.place_order(
            customer["customer_id"],
            "CHAIN01_PATRA_01",
            address["address_id"],
            [{"product_id": 1, "quantity": 1, "extra_ids": []}],
            "cash",
            database_path=self.database_path,
        )

    def test_store_analytics_separates_multiple_orders_and_reviews(self) -> None:
        for rating in (2, 4):
            order_id = self._place_sample_order()
            with connect_database(self.database_path) as connection:
                connection.execute(
                    "UPDATE orders SET status = 'Completed' WHERE order_id = ?",
                    (order_id,),
                )
                connection.execute(
                    """
                    UPDATE deliveries
                    SET courier_id = 1,
                        assigned_at = '2026-12-15 11:30:00',
                        status = 'Delivered',
                        picked_up_at = '2026-12-15 12:00:00',
                        completed_at = '2026-12-15 12:30:00'
                    WHERE order_id = ?
                    """,
                    (order_id,),
                )
                connection.commit()
            services.add_review(
                1,
                order_id,
                rating,
                f"Benchmark review rating {rating}",
                database_path=self.database_path,
            )

        analytics = services.get_analytics(self.database_path)
        store = next(
            row
            for row in analytics["top_stores"]
            if row["store_id"] == "CHAIN01_PATRA_01"
        )
        self.assertEqual(store["order_count"], 3)
        self.assertEqual(store["review_count"], 2)
        self.assertAlmostEqual(store["average_rating"], 3.0)
        self.assertAlmostEqual(store["delivered_order_value"], 45.25)

    def test_reset_database_drops_tables_with_foreign_keys_enabled(self) -> None:
        reset_database(self.database_path)

        with connect_database(self.database_path) as connection:
            self.assertEqual(
                connection.execute("SELECT COUNT(*) FROM stores").fetchone()[0],
                14,
            )
            self.assertEqual(
                connection.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
                80,
            )
            self.assertEqual(
                connection.execute("PRAGMA foreign_key_check").fetchall(),
                [],
            )

    def test_address_owner_can_have_only_one_address(self) -> None:
        with connect_database(self.database_path) as connection:
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute(
                    """
                    INSERT INTO addresses (city, street, number, postal_code, customer_id)
                    VALUES ('Patras', 'Duplicate Street', '1', '26221', 1)
                    """
                )
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute(
                    """
                    INSERT INTO addresses (city, street, number, postal_code, store_id)
                    VALUES ('Patras', 'Duplicate Store Street', '2', '26221', ?)
                    """,
                    ("CHAIN01_PATRA_01",),
                )

    def test_store_menu_with_extras_uses_one_query_and_matches_catalog(self) -> None:
        real_connect_database = services.connect_database
        statements: list[str] = []

        @contextmanager
        def counting_connection(database_path: Any = None) -> Any:
            with real_connect_database(database_path) as connection:
                class CountingConnection:
                    def execute(
                        self,
                        statement: str,
                        parameters: tuple[Any, ...] = (),
                    ) -> Any:
                        statements.append(statement)
                        return connection.execute(statement, parameters)

                yield CountingConnection()

        with patch.object(
            services, "connect_database", side_effect=counting_connection
        ):
            menu = services.get_store_menu_with_extras(
                "CHAIN01_PATRA_01", self.database_path
            )

        self.assertEqual(len(statements), 1)
        self.assertEqual(
            {
                product["product_id"]: [
                    extra["extra_id"] for extra in product["extras"]
                ]
                for product in menu
            },
            {1: [1, 3, 2], 2: [1, 3, 2], 3: [1, 3], 4: [1, 2]},
        )
        expected = []
        for product in services.get_store_menu(
            "CHAIN01_PATRA_01", self.database_path
        ):
            expected.append({
                **dict(product),
                "extras": [
                    dict(extra)
                    for extra in services.get_product_extras(
                        product["product_id"], self.database_path
                    )
                ],
            })
        self.assertEqual(menu, expected)

    def test_order_queries_return_stable_paginated_slices(self) -> None:
        order_ids = [self._place_sample_order() for _ in range(3)]
        for order_id in order_ids:
            services.update_order_status(
                "CHAIN01_PATRA_01", order_id, "Preparing", self.database_path
            )
            services.update_order_status(
                "CHAIN01_PATRA_01", order_id, "Ready", self.database_path
            )

        history = services.get_order_history(1, self.database_path)
        reviewable_orders = services.get_reviewable_orders(1, self.database_path)
        store_orders = services.get_store_orders(
            "CHAIN01_PATRA_01", self.database_path
        )
        ready_deliveries = services.list_ready_deliveries(self.database_path)
        self.assertEqual(
            services.get_order_history(
                1, self.database_path, limit=2, offset=1
            ),
            history[1:3],
        )
        self.assertEqual(
            services.get_order_history(1, self.database_path, offset=1),
            history[1:],
        )
        self.assertEqual(
            services.get_reviewable_orders(
                1, self.database_path, limit=2, offset=1
            ),
            reviewable_orders[1:3],
        )
        self.assertEqual(
            services.get_store_orders(
                "CHAIN01_PATRA_01", self.database_path, limit=2, offset=1
            ),
            store_orders[1:3],
        )
        self.assertEqual(
            services.list_ready_deliveries(
                self.database_path, limit=2, offset=1
            ),
            ready_deliveries[1:3],
        )

        for delivery in ready_deliveries:
            services.assign_delivery(
                delivery["delivery_id"], 1, self.database_path
            )
        courier_deliveries = services.get_courier_deliveries(
            1, self.database_path
        )
        self.assertEqual(
            services.get_courier_deliveries(
                1, self.database_path, limit=2, offset=1
            ),
            courier_deliveries[1:3],
        )

    def test_order_query_pagination_rejects_invalid_values(self) -> None:
        with self.assertRaisesRegex(ValueError, "limit"):
            services.get_order_history(1, self.database_path, limit=0)
        with self.assertRaisesRegex(ValueError, "offset"):
            services.list_ready_deliveries(self.database_path, offset=-1)


if __name__ == "__main__":
    unittest.main()
