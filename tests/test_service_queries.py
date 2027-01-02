from contextlib import contextmanager
from pathlib import Path
import sqlite3
import tempfile
import threading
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

    def test_store_and_courier_analytics(self) -> None:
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
        elena = next(
            row
            for row in analytics["delivery_times"]
            if row["courier_id"] == 4
        )
        self.assertEqual(elena["completed_deliveries"], 8)
        self.assertEqual(elena["average_delivery_minutes"], 20.0)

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

    def test_local_sqlite_connection_uses_wal_mode(self) -> None:
        with connect_database(self.database_path) as connection:
            self.assertEqual(
                connection.execute("PRAGMA journal_mode").fetchone()[0].lower(),
                "wal",
            )
            self.assertEqual(
                connection.execute("PRAGMA foreign_keys").fetchone()[0],
                1,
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

    def test_delete_review_is_limited_to_its_customer(self) -> None:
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
            1, order_id, 5, "Owned review", database_path=self.database_path
        )
        review_id = services.get_customer_reviews(1, self.database_path)[0]["review_id"]

        with self.assertRaisesRegex(ValueError, "not found for this customer"):
            services.delete_review(review_id, 2, self.database_path)
        self.assertEqual(len(services.get_customer_reviews(1, self.database_path)), 1)

        services.delete_review(review_id, 1, self.database_path)
        self.assertEqual(services.get_customer_reviews(1, self.database_path), [])

    def test_delete_product_cascades_unused_extras_and_rejects_ordered_product(self) -> None:
        with connect_database(self.database_path) as connection:
            connection.execute(
                """
                INSERT INTO products
                    (product_id, store_id, category_id, name, current_price, description)
                VALUES (900001, 'CHAIN01_PATRA_01', 1, 'Unused deletion test', 4.00, '')
                """
            )
            connection.execute(
                "INSERT INTO product_extras (product_id, extra_id) VALUES (900001, 1)"
            )
            connection.commit()

        services.delete_product(900001, "CHAIN01_PATRA_01", self.database_path)
        with connect_database(self.database_path) as connection:
            self.assertIsNone(
                connection.execute(
                    "SELECT 1 FROM products WHERE product_id = 900001"
                ).fetchone()
            )
            self.assertIsNone(
                connection.execute(
                    "SELECT 1 FROM product_extras WHERE product_id = 900001"
                ).fetchone()
            )

        with self.assertRaisesRegex(ValueError, "past orders"):
            services.delete_product(1, "CHAIN01_PATRA_01", self.database_path)
        with connect_database(self.database_path) as connection:
            self.assertIsNotNone(
                connection.execute(
                    "SELECT 1 FROM products WHERE product_id = 1"
                ).fetchone()
            )

    def test_cancel_pending_order_cascades_order_children(self) -> None:
        customer = services.get_customer_by_username(
            "customer_1", self.database_path
        )
        address = services.get_customer_addresses(
            customer["customer_id"], self.database_path
        )[0]
        order_id = services.place_order(
            customer["customer_id"],
            "CHAIN01_PATRA_01",
            address["address_id"],
            [{"product_id": 1, "quantity": 1, "extra_ids": [1]}],
            "cash",
            database_path=self.database_path,
        )
        with connect_database(self.database_path) as connection:
            self.assertEqual(
                connection.execute(
                    """
                    SELECT
                        (SELECT COUNT(*) FROM order_lines WHERE order_id = ?) +
                        (SELECT COUNT(*) FROM payments WHERE order_id = ?) +
                        (SELECT COUNT(*) FROM deliveries WHERE order_id = ?)
                    """,
                    (order_id, order_id, order_id),
                ).fetchone()[0],
                3,
            )
            line_id = connection.execute(
                "SELECT line_id FROM order_lines WHERE order_id = ?", (order_id,)
            ).fetchone()[0]
            self.assertEqual(
                connection.execute(
                    "SELECT COUNT(*) FROM order_line_extras WHERE line_id = ?",
                    (line_id,),
                ).fetchone()[0],
                1,
            )

        services.cancel_pending_order(order_id, customer["customer_id"], self.database_path)
        with connect_database(self.database_path) as connection:
            for table, column in (
                ("orders", "order_id"),
                ("order_lines", "order_id"),
                ("payments", "order_id"),
                ("deliveries", "order_id"),
            ):
                self.assertEqual(
                    connection.execute(
                        f"SELECT COUNT(*) FROM {table} WHERE {column} = ?",
                        (order_id,),
                    ).fetchone()[0],
                    0,
                    table,
                )
            self.assertEqual(
                connection.execute(
                    "SELECT COUNT(*) FROM order_line_extras WHERE line_id = ?",
                    (line_id,),
                ).fetchone()[0],
                0,
            )

    def test_cancel_pending_order_rejects_preparing_and_completed_orders(self) -> None:
        customer = services.get_customer_by_username(
            "customer_1", self.database_path
        )
        preparing_order = self._place_sample_order()
        services.update_order_status(
            "CHAIN01_PATRA_01", preparing_order, "Preparing", self.database_path
        )

        completed_order = self._place_sample_order()
        with connect_database(self.database_path) as connection:
            connection.execute(
                "UPDATE orders SET status = 'Completed' WHERE order_id = ?",
                (completed_order,),
            )
            connection.commit()

        for order_id in (preparing_order, completed_order):
            with self.subTest(order_id=order_id):
                with self.assertRaisesRegex(ValueError, "Only Pending"):
                    services.cancel_pending_order(
                        order_id, customer["customer_id"], self.database_path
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

    def test_concurrent_delivery_assignment_has_one_winner(self) -> None:
        order_id = self._place_sample_order()
        with connect_database(self.database_path) as connection:
            connection.execute(
                "UPDATE orders SET status = 'Ready' WHERE order_id = ?",
                (order_id,),
            )
            delivery_id = connection.execute(
                "SELECT delivery_id FROM deliveries WHERE order_id = ?",
                (order_id,),
            ).fetchone()["delivery_id"]
            connection.commit()

        barrier = threading.Barrier(2)
        outcomes: list[tuple[int, str]] = []
        outcomes_lock = threading.Lock()

        def assign(courier_id: int) -> None:
            try:
                barrier.wait(timeout=5)
                services.assign_delivery(
                    delivery_id, courier_id, self.database_path
                )
                outcome = "success"
            except ValueError:
                outcome = "unavailable"
            except Exception as error:
                outcome = f"unexpected error: {error!r}"
            with outcomes_lock:
                outcomes.append((courier_id, outcome))

        threads = [
            threading.Thread(target=assign, args=(courier_id,))
            for courier_id in (1, 2)
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=15)

        self.assertTrue(all(not thread.is_alive() for thread in threads))
        self.assertEqual(len(outcomes), 2)
        self.assertEqual(
            sorted(outcome for _, outcome in outcomes),
            ["success", "unavailable"],
            outcomes,
        )
        winning_courier_id = next(
            courier_id for courier_id, outcome in outcomes if outcome == "success"
        )
        with connect_database(self.database_path) as connection:
            delivery = connection.execute(
                """
                SELECT courier_id, status
                FROM deliveries
                WHERE delivery_id = ?
                """,
                (delivery_id,),
            ).fetchone()
        self.assertEqual(delivery["courier_id"], winning_courier_id)
        self.assertEqual(delivery["status"], "Assigned")


if __name__ == "__main__":
    unittest.main()
