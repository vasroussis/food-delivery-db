#!/usr/bin/env python3
"""Standalone local SQLite schema, seeding, and performance benchmark."""

from __future__ import annotations

import argparse
import random
import sqlite3
import statistics
import sys
import time
import types
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterable, Sequence


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = PROJECT_ROOT / "db" / "schema.sql"
EXPLICIT_INDEXES = {
    "idx_orders_customer_date": "CREATE INDEX IF NOT EXISTS idx_orders_customer_date ON orders(customer_id, order_date DESC)",
    "idx_orders_store_status": "CREATE INDEX IF NOT EXISTS idx_orders_store_status ON orders(store_id, status)",
    "idx_order_lines_order": "CREATE INDEX IF NOT EXISTS idx_order_lines_order ON order_lines(order_id)",
    "idx_order_line_extras_line": "CREATE INDEX IF NOT EXISTS idx_order_line_extras_line ON order_line_extras(line_id)",
    "idx_deliveries_status_courier": "CREATE INDEX IF NOT EXISTS idx_deliveries_status_courier ON deliveries(status, courier_id)",
    "idx_deliveries_courier_assigned": "CREATE INDEX IF NOT EXISTS idx_deliveries_courier_assigned ON deliveries(courier_id, assigned_at DESC, delivery_id DESC)",
    "idx_reviews_store": "CREATE INDEX IF NOT EXISTS idx_reviews_store ON reviews(store_id)",
}
TOTAL_TRIGGERS = (
    "order_lines_total_after_insert",
    "order_lines_total_after_update",
    "order_lines_total_after_delete",
    "order_line_extras_total_after_insert",
    "order_line_extras_total_after_update",
    "order_line_extras_total_after_delete",
    "deliveries_total_after_insert",
    "deliveries_total_after_update",
    "orders_total_after_service_fee_update",
)


def batched(rows: Iterable[tuple], size: int = 2000) -> Iterable[list[tuple]]:
    batch: list[tuple] = []
    for row in rows:
        batch.append(row)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch


def local_database_path(value: str) -> Path:
    path = Path(value)
    if str(path).lower().startswith(("http://", "https://", "libsql://")):
        raise argparse.ArgumentTypeError("Remote databases are not allowed; use a local SQLite file")
    return path if path.is_absolute() else (PROJECT_ROOT / path)


def connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA journal_mode = WAL")
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def active_pragmas(connection: sqlite3.Connection) -> dict[str, str]:
    synchronous_names = {
        0: "OFF",
        1: "NORMAL",
        2: "FULL",
        3: "EXTRA",
    }
    synchronous = connection.execute("PRAGMA synchronous").fetchone()[0]
    return {
        "foreign_keys": str(connection.execute("PRAGMA foreign_keys").fetchone()[0]),
        "journal_mode": str(connection.execute("PRAGMA journal_mode").fetchone()[0]),
        "synchronous": f"{synchronous} ({synchronous_names.get(synchronous, 'UNKNOWN')})",
    }


def reset_database(path: Path) -> sqlite3.Connection:
    for candidate in (path, Path(str(path) + "-wal"), Path(str(path) + "-shm"), Path(str(path) + "-journal")):
        if candidate.exists():
            candidate.unlink()
    connection = connect(path)
    connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    connection.commit()
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def seed_database(connection: sqlite3.Connection, order_count: int, seed: int) -> tuple[dict[str, int], float]:
    rng = random.Random(seed)
    start = time.perf_counter()

    for trigger_name in TOTAL_TRIGGERS:
        connection.execute(f'DROP TRIGGER IF EXISTS "{trigger_name}"')

    connection.execute("BEGIN")
    stores = []
    cities = ["Patra", "Athens", "Thessaloniki", "Larisa", "Volos", "Ioannina", "Heraklion"]
    cuisines = ["Greek", "Italian", "Asian", "Mexican", "Burger", "Mediterranean"]
    for i in range(1, 51):
        city = cities[(i - 1) % len(cities)]
        store_id = f"CHAIN{i:02d}_{city.upper()}_{i:02d}"
        stores.append((
            store_id,
            f"{city} Kitchen {i:02d}",
            f"+30 26{rng.randint(10, 99)} {rng.randint(100000, 999999)}",
            cuisines[(i - 1) % len(cuisines)],
            round(rng.uniform(5, 12), 2),
            "10:00",
            "23:30",
            f"8FRG{rng.randint(100, 999)}",
        ))
    connection.executemany(
        "INSERT INTO stores (store_id, name, phone, cuisine_category, min_order, open_time, close_time, plus_code) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        stores,
    )

    category_names = ["Pizzas", "Burgers", "Pasta", "Salads", "Desserts", "Drinks", "Meat", "Seafood"]
    connection.executemany(
        "INSERT INTO categories (name) VALUES (?)",
        ((name,) for name in category_names),
    )

    extra_names = [
        "Extra mozzarella", "Olives", "Mushrooms", "Pepperoni", "Feta",
        "Jalapenos", "Roasted peppers", "Onion", "Bacon", "Fried egg",
        "Avocado", "Pesto", "Honey mustard", "Garlic sauce", "Extra cheese",
    ]
    extras = [(name, round(rng.uniform(0.5, 3.5), 2)) for name in extra_names]
    connection.executemany(
        "INSERT INTO extra_ingredients (name, current_price) VALUES (?, ?)",
        extras,
    )

    customers = []
    for i in range(1, 5001):
        customers.append((
            i,
            f"First{i}",
            f"Last{i}",
            f"customer{i}",
            f"customer{i}@benchmark.local",
            "benchmark-password",
            f"+30 69{rng.randint(10000000, 99999999)}",
            f"9FGG{i:05d}",
        ))
    connection.executemany(
        "INSERT INTO customers (customer_id, first_name, last_name, username, email, password, phone, plus_code) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        customers,
    )

    customer_addresses = []
    for i in range(1, 5001):
        customer_addresses.append((
            rng.choice(["Patra", "Athens", "Thessaloniki", "Larisa"]),
            f"Benchmark Street {rng.randint(1, 250)}",
            str(rng.randint(1, 300)),
            f"{rng.randint(10000, 99999)}",
            i,
            None,
        ))
    store_addresses = [
        ("Patra", f"Store Avenue {i}", str(i * 7), f"{30000 + i}", None, store_id)
        for i, (store_id, *_rest) in enumerate(stores, 1)
    ]
    connection.executemany(
        "INSERT INTO addresses (city, street, number, postal_code, customer_id, store_id) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        customer_addresses + store_addresses,
    )

    couriers = []
    for i in range(1, 101):
        couriers.append((i, f"Courier{i}", f"Driver{i}", f"+30 69{rng.randint(10000000, 99999999)}"))
    connection.executemany(
        "INSERT INTO couriers (courier_id, first_name, last_name, phone) VALUES (?, ?, ?, ?)",
        couriers,
    )
    connection.commit()

    products = []
    product_id = 1
    product_names = [
        "Classic Pizza", "Margherita", "Beef Burger", "Chicken Burger", "Carbonara",
        "Greek Salad", "Chocolate Cake", "Fresh Lemonade", "Grilled Chicken", "Sea Bass",
    ]
    for store_index, (store_id, *_rest) in enumerate(stores, 1):
        for offset, base_name in enumerate(product_names, 1):
            category_id = ((offset - 1) % len(category_names)) + 1
            products.append((
                product_id,
                store_id,
                category_id,
                f"{base_name} #{store_index:02d}",
                round(rng.uniform(5, 25), 2),
                round(rng.choice([0, 0, 0, 5, 10, 15]), 2),
                f"Synthetic {base_name.lower()} from store {store_index}",
            ))
            product_id += 1
    connection.executemany(
        "INSERT INTO products (product_id, store_id, category_id, name, current_price, discount, description) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        products,
    )

    product_extras = []
    for product in products:
        pid = product[0]
        linked = rng.sample(range(1, 16), rng.randint(2, 6))
        for extra_id in linked:
            product_extras.append((pid, extra_id))
    connection.executemany(
        "INSERT INTO product_extras (product_id, extra_id) VALUES (?, ?)",
        product_extras,
    )
    connection.commit()

    now = datetime.now().replace(microsecond=0)
    orders = []
    payments = []
    deliveries = []
    order_lines = []
    line_extras = []
    line_id = 1
    eligible_delivered_orders: list[int] = []

    for order_id in range(1, order_count + 1):
        customer_id = rng.randint(1, 5000)
        store_id = stores[rng.randint(0, len(stores) - 1)][0]
        order_date = now - timedelta(
            days=rng.randint(0, 180),
            minutes=rng.randint(0, 1439),
        )

        roll = rng.random()
        if roll < 0.70:
            status = "Completed"
        elif roll < 0.82:
            status = "Ready"
        elif roll < 0.94:
            status = "Preparing"
        else:
            status = "Pending"

        service_fee = round(rng.choice([0.5, 0.5, 0.5, 1.0]), 2)
        address_id = customer_id
        address_row = connection.execute(
            "SELECT city, street, number, postal_code FROM addresses WHERE address_id=?",
            (address_id,),
        ).fetchone()
        snapshot = f"{address_row['street']} {address_row['number']}, {address_row['city']}, {address_row['postal_code']}"
        orders.append((
            order_id, customer_id, store_id, order_date.isoformat(sep=" "),
            status, service_fee, snapshot, "", 0.0,
        ))

        method = rng.choice(["cash", "card"])
        if status == "Completed":
            payment_status = "Paid"
        elif status == "Pending" and method == "cash":
            payment_status = "Pending"
        else:
            payment_status = rng.choice(["Pending", "Paid"])
        payments.append((
            order_id, order_id, method,
            "Cash on delivery" if method == "cash" else "DemoPay",
            payment_status,
        ))

        if status == "Completed":
            assigned = order_date + timedelta(minutes=rng.randint(5, 30))
            picked = assigned + timedelta(minutes=rng.randint(10, 45))
            completed = picked + timedelta(minutes=rng.randint(15, 90))
            deliveries.append((
                order_id, order_id, rng.randint(1, 100), round(rng.uniform(1.5, 5), 2),
                "Delivered", assigned.isoformat(sep=" "), picked.isoformat(sep=" "),
                completed.isoformat(sep=" "),
            ))
            eligible_delivered_orders.append(order_id)
        elif status == "Ready" and rng.random() < 0.5:
            assigned = order_date + timedelta(minutes=rng.randint(5, 20))
            deliveries.append((
                order_id, order_id, rng.randint(1, 100), round(rng.uniform(1.5, 5), 2),
                "Assigned", assigned.isoformat(sep=" "), None, None,
            ))
        else:
            deliveries.append((
                order_id, order_id, None, round(rng.uniform(1.5, 5), 2),
                "Pending", None, None, None,
            ))

        store_products = products[((int(store_id.split("_")[0][5:]) - 1) * 10):((int(store_id.split("_")[0][5:]) - 1) * 10) + 10]
        for _ in range(rng.randint(2, 4)):
            product = rng.choice(store_products)
            quantity = rng.randint(1, 3)
            discounted = product[4] * (100 - product[5]) / 100
            unit_price = round(discounted, 2)
            order_lines.append((line_id, order_id, product[0], quantity, unit_price))

            available_extra_ids = [
                extra_id for (pid, extra_id) in product_extras if pid == product[0]
            ]
            if available_extra_ids and rng.random() < 0.55:
                chosen = rng.choice(available_extra_ids)
                extra_price = extras[chosen - 1][1] * quantity
                line_extras.append((line_id, chosen, round(extra_price, 2)))
            line_id += 1

        if len(orders) == 2000:
            connection.executemany(
                "INSERT INTO orders (order_id, customer_id, store_id, order_date, status, service_fee, delivery_address_snapshot, notes, total_amount) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                orders,
            )
            connection.executemany(
                "INSERT INTO payments (transaction_id, order_id, method, provider, status) "
                "VALUES (?, ?, ?, ?, ?)",
                payments,
            )
            connection.executemany(
                "INSERT INTO deliveries (delivery_id, order_id, courier_id, delivery_cost, status, assigned_at, picked_up_at, completed_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                deliveries,
            )
            connection.executemany(
                "INSERT INTO order_lines (line_id, order_id, product_id, quantity, unit_price_snapshot) "
                "VALUES (?, ?, ?, ?, ?)",
                order_lines,
            )
            connection.executemany(
                "INSERT INTO order_line_extras (line_id, extra_id, extra_price_snapshot) "
                "VALUES (?, ?, ?)",
                line_extras,
            )
            orders, payments, deliveries, order_lines, line_extras = [], [], [], [], []
    connection.commit()

    if orders:
        connection.executemany(
            "INSERT INTO orders (order_id, customer_id, store_id, order_date, status, service_fee, delivery_address_snapshot, notes, total_amount) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            orders,
        )
        connection.executemany(
            "INSERT INTO payments (transaction_id, order_id, method, provider, status) "
            "VALUES (?, ?, ?, ?, ?)",
            payments,
        )
        connection.executemany(
            "INSERT INTO deliveries (delivery_id, order_id, courier_id, delivery_cost, status, assigned_at, picked_up_at, completed_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            deliveries,
        )
        connection.executemany(
            "INSERT INTO order_lines (line_id, order_id, product_id, quantity, unit_price_snapshot) "
            "VALUES (?, ?, ?, ?, ?)",
            order_lines,
        )
        connection.executemany(
            "INSERT INTO order_line_extras (line_id, extra_id, extra_price_snapshot) "
            "VALUES (?, ?, ?)",
            line_extras,
        )
        connection.commit()

    rng.shuffle(eligible_delivered_orders)
    review_count = min(len(eligible_delivered_orders), 18000 if order_count >= 2000 else max(1, int(order_count * 0.36)))
    reviews = []
    for review_id, order_id in enumerate(eligible_delivered_orders[:review_count], 1):
        row = connection.execute(
            "SELECT customer_id, store_id, order_date FROM orders WHERE order_id=?",
            (order_id,),
        ).fetchone()
        review_date = datetime.fromisoformat(row["order_date"]) + timedelta(days=rng.randint(1, 20))
        reviews.append((
            review_id,
            row["customer_id"],
            row["store_id"],
            order_id,
            rng.randint(1, 5),
            rng.choice(["Excellent food.", "Fast and tasty.", "Good value.", "Would order again.", "Solid experience."]),
            review_date.isoformat(sep=" "),
        ))
    connection.executemany(
        "INSERT INTO reviews (review_id, customer_id, store_id, order_id, rating, comment, review_date) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        reviews,
    )

    connection.execute("COMMIT")
    connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    connection.commit()

    connection.execute("""
        UPDATE orders
        SET total_amount =
            service_fee
            + COALESCE((SELECT delivery_cost FROM deliveries WHERE order_id = orders.order_id), 0)
            + COALESCE((
                SELECT SUM(ol.quantity * ol.unit_price_snapshot)
                FROM order_lines AS ol
                WHERE ol.order_id = orders.order_id
            ), 0)
            + COALESCE((
                SELECT SUM(ole.extra_price_snapshot)
                FROM order_lines AS ol
                JOIN order_line_extras AS ole ON ole.line_id = ol.line_id
                WHERE ol.order_id = orders.order_id
            ), 0)
    """)
    connection.commit()

    counts = {}
    for table in (
        "stores", "categories", "products", "extra_ingredients", "product_extras",
        "customers", "addresses", "couriers", "orders", "order_lines",
        "order_line_extras", "payments", "deliveries", "reviews",
    ):
        counts[table] = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    return counts, time.perf_counter() - start


def verify_database(connection: sqlite3.Connection) -> list[tuple]:
    foreign_key_errors = connection.execute("PRAGMA foreign_key_check").fetchall()
    mismatch_count = connection.execute("""
        SELECT COUNT(*)
        FROM orders AS o
        LEFT JOIN (
            SELECT ol.order_id,
                   SUM(ol.quantity * ol.unit_price_snapshot) AS line_value
            FROM order_lines AS ol
            GROUP BY ol.order_id
        ) lv ON lv.order_id = o.order_id
        LEFT JOIN (
            SELECT ol.order_id,
                   SUM(ole.extra_price_snapshot) AS extra_value
            FROM order_lines AS ol
            JOIN order_line_extras AS ole ON ole.line_id = ol.line_id
            GROUP BY ol.order_id
        ) ev ON ev.order_id = o.order_id
        LEFT JOIN deliveries AS d ON d.order_id = o.order_id
        WHERE ABS(o.total_amount - (
            o.service_fee
            + COALESCE(d.delivery_cost, 0)
            + COALESCE(lv.line_value, 0)
            + COALESCE(ev.extra_value, 0)
        )) > 0.001
    """).fetchone()[0]
    if foreign_key_errors:
        raise RuntimeError(f"foreign_key_check failed: {[tuple(row) for row in foreign_key_errors]}")
    if mismatch_count:
        raise RuntimeError(f"{mismatch_count} orders have totals that do not match the trigger formula")
    trigger_count = connection.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE type='trigger'"
    ).fetchone()[0]
    if trigger_count != 11:
        raise RuntimeError(f"Expected 11 triggers after seeding, found {trigger_count}")
    return foreign_key_errors


def benchmark_live_orders(connection: sqlite3.Connection, path: Path) -> dict[str, float]:
    sys.path.insert(0, str(PROJECT_ROOT))
    try:
        import libsql  # type: ignore[import-not-found]
    except ModuleNotFoundError:
        libsql_stub = types.ModuleType("libsql")
        libsql_stub.connect = lambda *_args, **_kwargs: (_ for _ in ()).throw(
            RuntimeError("Remote libSQL connections are disabled in benchmark.py")
        )
        libsql_stub.Cursor = object
        libsql_stub.Connection = object
        sys.modules["libsql"] = libsql_stub
    try:
        import dotenv  # type: ignore[import-not-found]
    except ModuleNotFoundError:
        dotenv_stub = types.ModuleType("dotenv")
        dotenv_stub.load_dotenv = lambda *_args, **_kwargs: False
        sys.modules["dotenv"] = dotenv_stub
    from src.services import place_order

    customer_id = 1
    address_id = connection.execute(
        "SELECT address_id FROM addresses WHERE customer_id=? AND store_id IS NULL ORDER BY address_id LIMIT 1",
        (customer_id,),
    ).fetchone()[0]
    store_id = connection.execute("SELECT store_id FROM stores ORDER BY store_id LIMIT 1").fetchone()[0]
    product_rows = connection.execute(
        "SELECT product_id FROM products WHERE store_id=? ORDER BY product_id LIMIT 10",
        (store_id,),
    ).fetchall()
    product_ids = [row[0] for row in product_rows]
    if not product_ids:
        raise RuntimeError("No products available for live benchmark")

    start = time.perf_counter()
    rng = random.Random(9102)
    for i in range(200):
        product_id = rng.choice(product_ids)
        extras = [
            row[0] for row in connection.execute(
                "SELECT extra_id FROM product_extras WHERE product_id=? ORDER BY extra_id LIMIT 2",
                (product_id,),
            ).fetchall()
        ]
        place_order(
            customer_id,
            store_id,
            address_id,
            [{
                "product_id": product_id,
                "quantity": rng.randint(1, 2),
                "extra_ids": extras[: rng.randint(0, len(extras))] if extras else [],
            }],
            "card" if i % 2 else "cash",
            notes="benchmark live order",
            database_path=path,
        )
    elapsed = time.perf_counter() - start
    return {
        "total_time": elapsed,
        "ms_per_order": elapsed * 1000 / 200,
        "orders_per_sec": 200 / elapsed,
    }


def drop_explicit_indexes(connection: sqlite3.Connection) -> None:
    with connection:
        for name in EXPLICIT_INDEXES:
            connection.execute(f'DROP INDEX IF EXISTS "{name}"')


def recreate_explicit_indexes(connection: sqlite3.Connection) -> None:
    with connection:
        for statement in EXPLICIT_INDEXES.values():
            connection.execute(statement)
        connection.execute("ANALYZE")


def query_definitions(connection: sqlite3.Connection) -> list[dict]:
    customer_id = connection.execute("SELECT customer_id FROM customers ORDER BY customer_id LIMIT 1").fetchone()[0]
    store_id = connection.execute("SELECT store_id FROM stores ORDER BY store_id LIMIT 1").fetchone()[0]
    order_id = connection.execute("SELECT order_id FROM orders ORDER BY order_id LIMIT 1").fetchone()[0]
    courier_id = connection.execute("SELECT courier_id FROM couriers ORDER BY courier_id LIMIT 1").fetchone()[0]

    return [
        {
            "name": "Customer order history",
            "sql": """
                SELECT o.order_id, s.name AS store_name, o.order_date, o.status,
                       o.total_amount, o.delivery_address_snapshot
                FROM orders AS o
                JOIN stores AS s ON s.store_id = o.store_id
                WHERE o.customer_id = ?
                ORDER BY o.order_date DESC, o.order_id DESC
                LIMIT 20
            """,
            "params": (customer_id,),
        },
        {
            "name": "Store incoming orders by status",
            "sql": """
                SELECT o.order_id, o.order_date, o.status, o.notes, o.total_amount,
                       c.first_name || ' ' || c.last_name AS customer_name
                FROM orders AS o
                JOIN customers AS c ON c.customer_id = o.customer_id
                WHERE o.store_id = ? AND o.status IN ('Pending', 'Preparing', 'Ready')
                ORDER BY o.order_date, o.order_id
                LIMIT 20
            """,
            "params": (store_id,),
        },
        {
            "name": "Store menu and extras",
            "sql": """
                SELECT p.product_id, p.name, c.name AS category, p.current_price,
                       p.discount, p.description, e.extra_id,
                       e.name AS extra_name, e.current_price AS extra_current_price
                FROM products AS p
                JOIN categories AS c ON c.category_id = p.category_id
                LEFT JOIN product_extras AS pe ON pe.product_id = p.product_id
                LEFT JOIN extra_ingredients AS e ON e.extra_id = pe.extra_id
                WHERE p.store_id = ?
                ORDER BY c.name, p.name, e.name
            """,
            "params": (store_id,),
        },
        {
            "name": "Order details lines and extras",
            "sql": """
                SELECT p.name AS product_name, ol.quantity, ol.unit_price_snapshot,
                       COALESCE(GROUP_CONCAT(e.name, ', '), '') AS extras
                FROM order_lines AS ol
                JOIN products AS p ON p.product_id = ol.product_id
                LEFT JOIN order_line_extras AS ole ON ole.line_id = ol.line_id
                LEFT JOIN extra_ingredients AS e ON e.extra_id = ole.extra_id
                WHERE ol.order_id = ?
                GROUP BY ol.line_id
                ORDER BY ol.line_id
            """,
            "params": (order_id,),
        },
        {
            "name": "Courier ready and assigned deliveries",
            "sql": """
                WITH ready_deliveries AS (
                    SELECT d.delivery_id, d.order_id, d.status,
                           s.name AS store_name, o.delivery_address_snapshot
                    FROM deliveries AS d
                    JOIN orders AS o ON o.order_id = d.order_id
                    JOIN stores AS s ON s.store_id = o.store_id
                    WHERE o.status = 'Ready'
                      AND d.status = 'Pending'
                      AND d.courier_id IS NULL
                    LIMIT 10
                ),
                assigned_deliveries AS (
                    SELECT d.delivery_id, d.order_id, d.status,
                           s.name AS store_name, o.delivery_address_snapshot
                    FROM deliveries AS d
                    JOIN orders AS o ON o.order_id = d.order_id
                    JOIN stores AS s ON s.store_id = o.store_id
                    WHERE d.courier_id = ?
                      AND d.status IN ('Assigned', 'Picked Up', 'Delivered')
                    ORDER BY d.assigned_at DESC, d.delivery_id DESC
                    LIMIT 20
                )
                SELECT 'ready' AS kind, delivery_id, order_id, status,
                       store_name, delivery_address_snapshot
                FROM ready_deliveries
                UNION ALL
                SELECT 'assigned' AS kind, delivery_id, order_id, status,
                       store_name, delivery_address_snapshot
                FROM assigned_deliveries
            """,
            "params": (courier_id,),
        },
        {
            "name": "Store reviews and analytics",
            "sql": """
                WITH delivered_orders AS (
                    SELECT o.store_id,
                           COUNT(*) AS order_count,
                           SUM(o.total_amount) AS delivered_revenue
                    FROM orders AS o
                    JOIN deliveries AS d ON d.order_id = o.order_id
                    WHERE o.store_id = ?
                      AND o.status = 'Completed'
                      AND d.status = 'Delivered'
                    GROUP BY o.store_id
                ),
                ratings AS (
                    SELECT store_id,
                           COUNT(*) AS review_count,
                           AVG(rating) AS average_rating
                    FROM reviews
                    WHERE store_id = ?
                      AND order_id IS NOT NULL
                    GROUP BY store_id
                )
                SELECT s.store_id, s.name,
                       COALESCE(r.review_count, 0) AS review_count,
                       r.average_rating,
                       COALESCE(v.order_count, 0) AS order_count,
                       COALESCE(v.delivered_revenue, 0) AS delivered_revenue
                FROM stores AS s
                LEFT JOIN ratings AS r ON r.store_id = s.store_id
                LEFT JOIN delivered_orders AS v ON v.store_id = s.store_id
                WHERE s.store_id = ?
            """,
            "params": (store_id, store_id, store_id),
        },
    ]


def normalize_rows(rows: Sequence[sqlite3.Row]) -> list[tuple]:
    return [tuple(row) for row in rows]


def explain(connection: sqlite3.Connection, sql: str, params: tuple) -> list[str]:
    return [
        " | ".join(str(value) for value in row)
        for row in connection.execute("EXPLAIN QUERY PLAN " + sql, params).fetchall()
    ]


def measure_query(connection: sqlite3.Connection, sql: str, params: tuple, runs: int) -> tuple[list[float], list[tuple], list[str]]:
    connection.execute(sql, params).fetchall()
    timings = []
    for _ in range(runs):
        started = time.perf_counter()
        rows = connection.execute(sql, params).fetchall()
        timings.append((time.perf_counter() - started) * 1000)
    plan = explain(connection, sql, params)
    return timings, normalize_rows(rows), plan


def plan_change(before: list[str], after: list[str]) -> str:
    def summary(plan: list[str]) -> str:
        text = " ".join(plan).upper()
        if "SCAN" in text:
            return "SCAN"
        if "USING INDEX IDX_" in text or "IDX_" in text:
            return "SEARCH"
        if "SEARCH " in text:
            return "SEARCH"
        return "OTHER"
    return f"{summary(before)} -> {summary(after)}"


def markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    widths = [len(header) for header in headers]
    for row in rows:
        for i, value in enumerate(row):
            widths[i] = max(widths[i], len(value))
    def fmt(row: list[str]) -> str:
        return "| " + " | ".join(value.ljust(widths[i]) for i, value in enumerate(row)) + " |"
    separator = "| " + " | ".join("-" * width for width in widths) + " |"
    return "\n".join([fmt(headers), separator] + [fmt(row) for row in rows])


def print_and_collect_report(
    counts: dict[str, int],
    db_path: Path,
    pragmas: dict[str, str],
    seed_elapsed: float,
    live: dict[str, float],
    comparisons: list[dict],
    plans: dict[str, dict[str, list[str]]],
) -> str:
    print("\nDataset summary")
    count_rows = [[table, str(count)] for table, count in counts.items()]
    count_rows.append(["DB file size", f"{db_path.stat().st_size / (1024 * 1024):.2f} MB"])
    count_rows.append(["Total seed time", f"{seed_elapsed:.3f} s"])
    print(markdown_table(["Table", "Rows"], count_rows))

    print("\nActive SQLite PRAGMAs")
    pragma_rows = [[name, value] for name, value in pragmas.items()]
    print(markdown_table(["PRAGMA", "Active value"], pragma_rows))

    print("\nLive transactional write benchmark")
    print(markdown_table(
        ["Metric", "Value"],
        [
            ["Total time", f"{live['total_time']:.3f} s"],
            ["Average latency", f"{live['ms_per_order']:.3f} ms/order"],
            ["Throughput", f"{live['orders_per_sec']:.2f} orders/sec"],
        ],
    ))

    print("\nIndex comparison")
    index_rows = []
    for item in comparisons:
        without = round(item["without_median"], 3)
        with_ms = round(item["with_median"], 3)
        speedup = without / with_ms if with_ms else 0
        reduction = (without - with_ms) / without * 100 if without else 0
        index_rows.append([
            item["name"],
            f"{without:.3f}",
            f"{with_ms:.3f}",
            f"{speedup:.2f}x",
            f"{reduction:.1f}%",
            item["plan_change"],
        ])
    print(markdown_table(
        ["Query Name", "Without median (ms)", "With median (ms)", "Speedup", "Reduction", "Plan Change"],
        index_rows,
    ))

    print("\nDetailed EXPLAIN QUERY PLAN")
    for name, plan_pair in plans.items():
        print(f"\n### {name}")
        print("Before:")
        for detail in plan_pair["before"]:
            print("  " + detail)
        print("After:")
        for detail in plan_pair["after"]:
            print("  " + detail)

    lines = [
        "# Local SQLite Benchmark Report",
        "",
        "## Dataset summary",
        "",
        markdown_table(["Table", "Rows"], count_rows),
        "",
        "## Active SQLite PRAGMAs",
        "",
        markdown_table(["PRAGMA", "Active value"], pragma_rows),
        "",
        "## Live transactional write benchmark",
        "",
        markdown_table(
            ["Metric", "Value"],
            [
                ["Total time", f"{live['total_time']:.3f} s"],
                ["Average latency", f"{live['ms_per_order']:.3f} ms/order"],
                ["Throughput", f"{live['orders_per_sec']:.2f} orders/sec"],
            ],
        ),
        "",
        "## Index comparison",
        "",
        markdown_table(
            ["Query Name", "Without median (ms)", "With median (ms)", "Speedup", "Reduction", "Plan Change"],
            index_rows,
        ),
        "",
        "## Detailed EXPLAIN QUERY PLAN",
        "",
    ]
    for name, plan_pair in plans.items():
        lines.extend([f"### {name}", "", "Before:", "```text"])
        lines.extend(plan_pair["before"])
        lines.extend(["```", "", "After:", "```text"])
        lines.extend(plan_pair["after"])
        lines.extend(["```", ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Benchmark a fresh local SQLite database")
    parser.add_argument("--orders", type=int, default=50000, help="number of orders to seed")
    parser.add_argument("--db", type=local_database_path, default=PROJECT_ROOT / "benchmark.db")
    parser.add_argument("--runs", type=int, default=5, help="timed iterations per read query")
    parser.add_argument("--seed", type=int, default=42, help="deterministic random seed")
    parser.add_argument("--save-report", type=Path, default=None, help="optional Markdown report path")
    args = parser.parse_args()

    if args.orders < 1:
        parser.error("--orders must be at least 1")
    if args.runs < 1:
        parser.error("--runs must be at least 1")

    db_path: Path = args.db
    print(f"Using local SQLite database: {db_path}")
    connection = reset_database(db_path)
    counts, seed_elapsed = seed_database(connection, args.orders, args.seed)
    verify_database(connection)
    print("Integrity: PRAGMA foreign_key_check passed; totals and 11 triggers verified")

    live = benchmark_live_orders(connection, db_path)

    queries = query_definitions(connection)
    drop_explicit_indexes(connection)

    before_results = {}
    before_plans = {}
    before_timings = {}
    for query in queries:
        timings, rows, plan = measure_query(connection, query["sql"], query["params"], args.runs)
        before_timings[query["name"]] = timings
        before_results[query["name"]] = rows
        before_plans[query["name"]] = plan

    recreate_explicit_indexes(connection)

    after_results = {}
    after_plans = {}
    after_timings = {}
    for query in queries:
        timings, rows, plan = measure_query(connection, query["sql"], query["params"], args.runs)
        after_timings[query["name"]] = timings
        after_results[query["name"]] = rows
        after_plans[query["name"]] = plan
        before_normalized = sorted(
            before_results[query["name"]],
            key=lambda row: tuple("" if value is None else str(value) for value in row),
        )
        after_normalized = sorted(
            rows,
            key=lambda row: tuple("" if value is None else str(value) for value in row),
        )
        if before_normalized != after_normalized:
            raise RuntimeError(f"Phase A and Phase B results differ for: {query['name']}")

    verify_database(connection)

    pragmas = active_pragmas(connection)
    comparisons = []
    plans = {}
    for query in queries:
        name = query["name"]
        before = before_timings[name]
        after = after_timings[name]
        comparisons.append({
            "name": name,
            "without_median": statistics.median(before),
            "with_median": statistics.median(after),
            "plan_change": plan_change(before_plans[name], after_plans[name]),
        })
        plans[name] = {"before": before_plans[name], "after": after_plans[name]}

    report = print_and_collect_report(
        counts, db_path, pragmas, seed_elapsed, live, comparisons, plans
    )
    if args.save_report:
        report_path = args.save_report if args.save_report.is_absolute() else (PROJECT_ROOT / args.save_report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report + "\n", encoding="utf-8")
        print(f"\nMarkdown report saved to: {report_path}")

    connection.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
