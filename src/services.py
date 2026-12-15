"""Business operations and parameterized SQL for the CLI and future UIs."""

from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Iterable

from .database import DatabasePath, DatabaseRow, connect_database
from .passwords import hash_password, verify_password


SERVICE_FEE = 0.50
DELIVERY_COST = 2.50


def _money(value: Any) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _pagination_clause(
    limit: int | None,
    offset: int,
) -> tuple[str, tuple[int, ...]]:
    if limit is not None and (
        not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0
    ):
        raise ValueError("limit must be a positive integer.")
    if (
        not isinstance(offset, int)
        or isinstance(offset, bool)
        or offset < 0
    ):
        raise ValueError("offset must be a non-negative integer.")

    if limit is None:
        if offset == 0:
            return "", ()
        return " LIMIT -1 OFFSET ?", (offset,)
    return " LIMIT ? OFFSET ?", (limit, offset)


def get_customer_by_username(
    username: str,
    database_path: DatabasePath = None,
) -> DatabaseRow | None:
    with connect_database(database_path) as connection:
        return connection.execute(
            """
            SELECT customer_id, username,
                   first_name || ' ' || last_name AS customer_name, email
            FROM customers
            WHERE username = ? COLLATE NOCASE
            """,
            (username.strip(),),
        ).fetchone()


def authenticate_customer(
    username: str,
    password: str,
    database_path: DatabasePath = None,
) -> DatabaseRow | None:
    with connect_database(database_path) as connection:
        customer = connection.execute(
            """
            SELECT customer_id, username,
                   first_name || ' ' || last_name AS customer_name, email, password
            FROM customers
            WHERE username = ? COLLATE NOCASE
            """,
            (username.strip(),),
        ).fetchone()
        if customer is None or not verify_password(password, customer["password"]):
            return None
        return {
            "customer_id": customer["customer_id"],
            "username": customer["username"],
            "customer_name": customer["customer_name"],
            "email": customer["email"],
        }


def register_customer(
    first_name: str,
    last_name: str,
    username: str,
    email: str,
    password: str,
    phone: str,
    plus_code: str,
    address: dict[str, str],
    database_path: DatabasePath = None,
) -> DatabaseRow:
    first_name = first_name.strip()
    last_name = last_name.strip()
    username = username.strip().lower()
    email = email.strip().lower()
    phone = phone.strip()
    plus_code = plus_code.strip()
    address = {key: value.strip() for key, value in address.items()}

    if not all((first_name, last_name, username, email, password, phone)):
        raise ValueError("All customer profile fields are required.")
    if len(username) < 5 or len(username) > 30 or not all(
        character.isalnum() or character in "._-" for character in username
    ):
        raise ValueError(
            "Username must be 5-30 characters and use only letters, numbers, '.', '_' or '-'."
        )
    if email.count("@") != 1 or any(character.isspace() for character in email):
        raise ValueError("Enter a valid email address.")
    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")
    if not all(address.get(field) for field in ("city", "street", "number", "postal_code")):
        raise ValueError("All delivery address fields are required.")

    with connect_database(database_path) as connection:
        with connection:
            existing_customer = connection.execute(
                """
                SELECT 1
                FROM customers
                WHERE username = ? COLLATE NOCASE OR email = ? COLLATE NOCASE
                LIMIT 1
                """,
                (username, email),
            ).fetchone()
            if existing_customer is not None:
                raise ValueError("That username or email is already registered.")

            connection.execute(
                """
                INSERT INTO customers
                    (first_name, last_name, username, email, password, phone, plus_code)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    first_name,
                    last_name,
                    username,
                    email,
                    hash_password(password),
                    phone,
                    plus_code,
                ),
            )
            customer = connection.execute(
                """
                SELECT customer_id, username,
                       first_name || ' ' || last_name AS customer_name, email
                FROM customers
                WHERE username = ?
                """,
                (username,),
            ).fetchone()
            if customer is None:
                raise RuntimeError("The new customer record could not be retrieved.")

            connection.execute(
                """
                INSERT INTO addresses (city, street, number, postal_code, customer_id)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    address["city"],
                    address["street"],
                    address["number"],
                    address["postal_code"],
                    customer["customer_id"],
                ),
            )
            return customer


def list_stores(
    cuisine: str | None = None,
    database_path: DatabasePath = None,
) -> list[DatabaseRow]:
    query = """
        SELECT store_id, name, cuisine_category, min_order, open_time, close_time
        FROM stores
    """
    parameters: tuple[Any, ...] = ()
    if cuisine:
        query += " WHERE cuisine_category LIKE ? COLLATE NOCASE"
        parameters = (f"%{cuisine}%",)
    query += " ORDER BY name"
    with connect_database(database_path) as connection:
        return connection.execute(query, parameters).fetchall()


def get_store_menu(
    store_id: str,
    database_path: DatabasePath = None,
) -> list[DatabaseRow]:
    with connect_database(database_path) as connection:
        return connection.execute(
            """
            SELECT p.product_id, p.name, c.name AS category, p.current_price,
                   p.discount, p.description
            FROM products AS p
            JOIN categories AS c ON c.category_id = p.category_id
            WHERE p.store_id = ?
            ORDER BY c.name, p.name
            """,
            (store_id,),
        ).fetchall()


def get_store_menu_with_extras(
    store_id: str,
    database_path: DatabasePath = None,
) -> list[dict[str, Any]]:
    with connect_database(database_path) as connection:
        rows = connection.execute(
            """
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
            (store_id,),
        ).fetchall()

    products: dict[int, dict[str, Any]] = {}
    for row in rows:
        product_id = int(row["product_id"])
        product = products.get(product_id)
        if product is None:
            product = {
                "product_id": product_id,
                "name": row["name"],
                "category": row["category"],
                "current_price": row["current_price"],
                "discount": row["discount"],
                "description": row["description"],
                "extras": [],
            }
            products[product_id] = product
        if row["extra_id"] is not None:
            product["extras"].append({
                "extra_id": row["extra_id"],
                "name": row["extra_name"],
                "current_price": row["extra_current_price"],
            })
    return list(products.values())


def get_product_extras(
    product_id: int,
    database_path: DatabasePath = None,
) -> list[DatabaseRow]:
    with connect_database(database_path) as connection:
        return connection.execute(
            """
            SELECT e.extra_id, e.name, e.current_price
            FROM product_extras AS pe
            JOIN extra_ingredients AS e ON e.extra_id = pe.extra_id
            WHERE pe.product_id = ?
            ORDER BY e.name
            """,
            (product_id,),
        ).fetchall()


def place_order(
    customer_id: int,
    store_id: str,
    address_id: int,
    items: Iterable[dict[str, Any]],
    payment_method: str,
    *,
    notes: str = "",
    database_path: DatabasePath = None,
) -> int:
    """Place the full order in one atomic transaction and return its ID."""
    if payment_method not in {"cash", "card"}:
        raise ValueError("Payment method must be 'cash' or 'card'.")
    item_list = list(items)
    if not item_list:
        raise ValueError("An order must contain at least one product.")

    with connect_database(database_path) as connection:
        with connection:
            address = connection.execute(
                """
                SELECT city, street, number, postal_code
                FROM addresses
                WHERE address_id = ? AND customer_id = ? AND store_id IS NULL
                """,
                (address_id, customer_id),
            ).fetchone()
            if address is None:
                raise ValueError("The selected delivery address does not belong to this customer.")

            store = connection.execute(
                "SELECT min_order FROM stores WHERE store_id = ?", (store_id,)
            ).fetchone()
            if store is None:
                raise ValueError("Store not found.")

            minimum_order = _money(store["min_order"])
            prepared_items: list[
                tuple[int, int, Decimal, list[tuple[int, Decimal]]]
            ] = []
            subtotal = Decimal("0.00")
            for item in item_list:
                product_id = int(item["product_id"])
                quantity = int(item["quantity"])
                if quantity <= 0:
                    raise ValueError("Product quantity must be greater than zero.")
                product = connection.execute(
                    """
                    SELECT current_price, discount
                    FROM products
                    WHERE product_id = ? AND store_id = ?
                    """,
                    (product_id, store_id),
                ).fetchone()
                if product is None:
                    raise ValueError(f"Product {product_id} is not available from this store.")

                current_price = Decimal(str(product["current_price"]))
                discount = Decimal(str(product["discount"]))
                unit_price = _money(current_price * (Decimal("100") - discount) / 100)

                extra_ids = list(dict.fromkeys(
                    int(extra_id) for extra_id in item.get("extra_ids", [])
                ))
                extras_by_id: dict[int, Decimal] = {}
                if extra_ids:
                    placeholders = ", ".join("?" for _ in extra_ids)
                    extras = connection.execute(
                        f"""
                        SELECT e.extra_id, e.current_price
                        FROM extra_ingredients AS e
                        JOIN product_extras AS pe ON pe.extra_id = e.extra_id
                        WHERE pe.product_id = ? AND e.extra_id IN ({placeholders})
                        """,
                        (product_id, *extra_ids),
                    ).fetchall()
                    extras_by_id = {
                        int(extra["extra_id"]): _money(extra["current_price"])
                        for extra in extras
                    }
                    for extra_id in extra_ids:
                        if extra_id not in extras_by_id:
                            raise ValueError(
                                f"Extra {extra_id} is not available for product {product_id}."
                            )

                selected_extras = [
                    (extra_id, extras_by_id[extra_id])
                    for extra_id in extra_ids
                ]
                subtotal += unit_price * quantity
                subtotal += sum(
                    (
                        extra_price * quantity
                        for _, extra_price in selected_extras
                    ),
                    Decimal("0.00"),
                )
                prepared_items.append(
                    (product_id, quantity, unit_price, selected_extras)
                )

            if subtotal < minimum_order:
                raise ValueError(
                    f"Order subtotal {subtotal:.2f} is below the store minimum "
                    f"of {minimum_order:.2f}."
                )

            address_snapshot = (
                f"{address['street']} {address['number']}, "
                f"{address['city']}, {address['postal_code']}"
            )
            cursor = connection.execute(
                """
                INSERT INTO orders
                    (customer_id, store_id, service_fee, delivery_address_snapshot, notes)
                VALUES (?, ?, ?, ?, ?)
                """,
                (customer_id, store_id, SERVICE_FEE, address_snapshot, notes),
            )
            order_id = int(cursor.lastrowid)

            for product_id, quantity, unit_price, selected_extras in prepared_items:
                line_cursor = connection.execute(
                    """
                    INSERT INTO order_lines
                        (order_id, product_id, quantity, unit_price_snapshot)
                    VALUES (?, ?, ?, ?)
                    """,
                    (order_id, product_id, quantity, float(unit_price)),
                )
                line_id = int(line_cursor.lastrowid)

                for extra_id, extra_price in selected_extras:
                    connection.execute(
                        """
                        INSERT INTO order_line_extras
                            (line_id, extra_id, extra_price_snapshot)
                        VALUES (?, ?, ?)
                        """,
                        (line_id, extra_id, float(extra_price * quantity)),
                    )

            connection.execute(
                """
                INSERT INTO payments (order_id, method, provider, status)
                VALUES (?, ?, ?, 'Pending')
                """,
                (order_id, payment_method, "DemoPay" if payment_method == "card" else "Cash on delivery"),
            )
            connection.execute(
                """
                INSERT INTO deliveries (order_id, delivery_cost, status)
                VALUES (?, ?, 'Pending')
                """,
                (order_id, DELIVERY_COST),
            )
            return order_id


def get_customer_addresses(
    customer_id: int,
    database_path: DatabasePath = None,
) -> list[DatabaseRow]:
    with connect_database(database_path) as connection:
        return connection.execute(
            """
            SELECT address_id, city, street, number, postal_code
            FROM addresses
            WHERE customer_id = ? AND store_id IS NULL
            ORDER BY address_id
            """,
            (customer_id,),
        ).fetchall()


def get_order_history(
    customer_id: int,
    database_path: DatabasePath = None,
    *,
    limit: int | None = None,
    offset: int = 0,
) -> list[DatabaseRow]:
    pagination, parameters = _pagination_clause(limit, offset)
    with connect_database(database_path) as connection:
        return connection.execute(
            """
            SELECT o.order_id, s.name AS store_name, o.order_date, o.status,
                   o.total_amount, o.delivery_address_snapshot
            FROM orders AS o
            JOIN stores AS s ON s.store_id = o.store_id
            WHERE o.customer_id = ?
            ORDER BY o.order_date DESC, o.order_id DESC
            """ + pagination,
            (customer_id, *parameters),
        ).fetchall()


def cancel_pending_order(
    order_id: int,
    customer_id: int,
    database_path: DatabasePath = None,
) -> None:
    with connect_database(database_path) as connection:
        with connection:
            order = connection.execute(
                """
                SELECT status
                FROM orders
                WHERE order_id = ? AND customer_id = ?
                """,
                (order_id, customer_id),
            ).fetchone()
            if order is None:
                raise ValueError("Order not found for this customer.")
            if order["status"] != "Pending":
                raise ValueError("Only Pending orders can be cancelled and deleted.")

            cursor = connection.execute(
                """
                DELETE FROM orders
                WHERE order_id = ? AND customer_id = ? AND status = 'Pending'
                """,
                (order_id, customer_id),
            )
            if cursor.rowcount == 0:
                raise ValueError("Pending order not found for this customer.")


def get_reviewable_orders(
    customer_id: int,
    database_path: DatabasePath = None,
    *,
    limit: int | None = None,
    offset: int = 0,
) -> list[DatabaseRow]:
    pagination, parameters = _pagination_clause(limit, offset)
    with connect_database(database_path) as connection:
        return connection.execute(
            """
            SELECT o.order_id, s.name AS store_name, d.completed_at
            FROM orders AS o
            JOIN stores AS s ON s.store_id = o.store_id
            JOIN deliveries AS d ON d.order_id = o.order_id
            LEFT JOIN reviews AS r ON r.order_id = o.order_id
            WHERE o.customer_id = ?
              AND o.status = 'Completed'
              AND d.status = 'Delivered'
              AND r.review_id IS NULL
            ORDER BY d.completed_at DESC, o.order_id DESC
            """ + pagination,
            (customer_id, *parameters),
        ).fetchall()


def add_review(
    customer_id: int,
    order_id: int,
    rating: int,
    comment: str = "",
    database_path: DatabasePath = None,
) -> None:
    if not 1 <= rating <= 5:
        raise ValueError("Rating must be between 1 and 5.")

    with connect_database(database_path) as connection:
        with connection:
            order = connection.execute(
                """
                SELECT o.store_id
                FROM orders AS o
                JOIN deliveries AS d ON d.order_id = o.order_id
                WHERE o.order_id = ?
                  AND o.customer_id = ?
                  AND o.status = 'Completed'
                  AND d.status = 'Delivered'
                """,
                (order_id, customer_id),
            ).fetchone()
            if order is None:
                raise ValueError("Only the customer of a delivered order can review it.")
            connection.execute(
                """
                INSERT INTO reviews (customer_id, store_id, order_id, rating, comment)
                VALUES (?, ?, ?, ?, ?)
                """,
                (customer_id, order["store_id"], order_id, rating, comment),
            )


def get_customer_reviews(
    customer_id: int,
    database_path: DatabasePath = None,
) -> list[DatabaseRow]:
    with connect_database(database_path) as connection:
        return connection.execute(
            """
            SELECT r.review_id, s.name AS store_name, r.order_id,
                   r.rating, r.comment, r.review_date
            FROM reviews AS r
            JOIN stores AS s ON s.store_id = r.store_id
            WHERE r.customer_id = ?
            ORDER BY r.review_date DESC, r.review_id DESC
            """,
            (customer_id,),
        ).fetchall()


def delete_review(
    review_id: int,
    customer_id: int,
    database_path: DatabasePath = None,
) -> None:
    with connect_database(database_path) as connection:
        with connection:
            cursor = connection.execute(
                "DELETE FROM reviews WHERE review_id = ? AND customer_id = ?",
                (review_id, customer_id),
            )
            if cursor.rowcount == 0:
                raise ValueError("Review not found for this customer.")


def get_store_orders(
    store_id: str,
    database_path: DatabasePath = None,
    *,
    limit: int | None = None,
    offset: int = 0,
) -> list[DatabaseRow]:
    pagination, parameters = _pagination_clause(limit, offset)
    with connect_database(database_path) as connection:
        return connection.execute(
            """
            SELECT o.order_id, o.order_date, o.status, o.notes, o.total_amount,
                   c.first_name || ' ' || c.last_name AS customer_name
            FROM orders AS o
            JOIN customers AS c ON c.customer_id = o.customer_id
            WHERE o.store_id = ? AND o.status IN ('Pending', 'Preparing', 'Ready')
            ORDER BY o.order_date, o.order_id
            """ + pagination,
            (store_id, *parameters),
        ).fetchall()


def get_order_items(
    order_id: int,
    database_path: DatabasePath = None,
) -> list[DatabaseRow]:
    with connect_database(database_path) as connection:
        return connection.execute(
            """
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
            (order_id,),
        ).fetchall()


def update_order_status(
    store_id: str,
    order_id: int,
    new_status: str,
    database_path: DatabasePath = None,
) -> None:
    transitions = {"Pending": "Preparing", "Preparing": "Ready"}
    with connect_database(database_path) as connection:
        with connection:
            row = connection.execute(
                "SELECT status FROM orders WHERE order_id = ? AND store_id = ?",
                (order_id, store_id),
            ).fetchone()
            if row is None:
                raise ValueError("Order not found for this store.")
            if transitions.get(row["status"]) != new_status:
                raise ValueError(f"Cannot change order status from {row['status']} to {new_status}.")
            connection.execute(
                "UPDATE orders SET status = ? WHERE order_id = ?",
                (new_status, order_id),
            )


def update_product_price(
    store_id: str,
    product_id: int,
    new_price: float,
    database_path: DatabasePath = None,
) -> None:
    if new_price < 0:
        raise ValueError("Price cannot be negative.")
    with connect_database(database_path) as connection:
        with connection:
            cursor = connection.execute(
                """
                UPDATE products SET current_price = ?
                WHERE product_id = ? AND store_id = ?
                """,
                (new_price, product_id, store_id),
            )
            if cursor.rowcount == 0:
                raise ValueError("Product not found for this store.")


def delete_product(
    product_id: int,
    store_id: str,
    database_path: DatabasePath = None,
) -> None:
    with connect_database(database_path) as connection:
        with connection:
            product = connection.execute(
                """
                SELECT 1
                FROM products
                WHERE product_id = ? AND store_id = ?
                """,
                (product_id, store_id),
            ).fetchone()
            if product is None:
                raise ValueError("Product not found for this store.")

            ordered = connection.execute(
                "SELECT 1 FROM order_lines WHERE product_id = ? LIMIT 1",
                (product_id,),
            ).fetchone()
            if ordered is not None:
                raise ValueError(
                    "Cannot delete this product because it appears in past orders."
                )

            cursor = connection.execute(
                "DELETE FROM products WHERE product_id = ? AND store_id = ?",
                (product_id, store_id),
            )
            if cursor.rowcount == 0:
                raise ValueError("Product not found for this store.")


def list_ready_deliveries(
    database_path: DatabasePath = None,
    *,
    limit: int | None = None,
    offset: int = 0,
) -> list[DatabaseRow]:
    pagination, parameters = _pagination_clause(limit, offset)
    with connect_database(database_path) as connection:
        return connection.execute(
            """
            SELECT d.delivery_id, d.order_id, s.name AS store_name,
                   o.delivery_address_snapshot, d.status
            FROM deliveries AS d
            JOIN orders AS o ON o.order_id = d.order_id
            JOIN stores AS s ON s.store_id = o.store_id
            WHERE o.status = 'Ready'
              AND d.status = 'Pending'
              AND d.courier_id IS NULL
            ORDER BY o.order_date, d.delivery_id
            """ + pagination,
            parameters,
        ).fetchall()


def list_couriers(database_path: DatabasePath = None) -> list[DatabaseRow]:
    with connect_database(database_path) as connection:
        return connection.execute(
            "SELECT courier_id, first_name, last_name FROM couriers ORDER BY courier_id"
        ).fetchall()


def assign_delivery(
    delivery_id: int,
    courier_id: int,
    database_path: DatabasePath = None,
) -> None:
    with connect_database(database_path) as connection:
        with connection:
            cursor = connection.execute(
                """
                UPDATE deliveries
                SET courier_id = ?, status = 'Assigned', assigned_at = CURRENT_TIMESTAMP
                WHERE delivery_id = ? AND status = 'Pending' AND courier_id IS NULL
                  AND order_id IN (SELECT order_id FROM orders WHERE status = 'Ready')
                """,
                (courier_id, delivery_id),
            )
            if cursor.rowcount == 0:
                raise ValueError("Delivery is no longer available or the order is not ready.")


def get_courier_deliveries(
    courier_id: int,
    database_path: DatabasePath = None,
    *,
    limit: int | None = None,
    offset: int = 0,
) -> list[DatabaseRow]:
    pagination, parameters = _pagination_clause(limit, offset)
    with connect_database(database_path) as connection:
        return connection.execute(
            """
            SELECT d.delivery_id, d.order_id, d.status, s.name AS store_name,
                   o.delivery_address_snapshot
            FROM deliveries AS d
            JOIN orders AS o ON o.order_id = d.order_id
            JOIN stores AS s ON s.store_id = o.store_id
            WHERE d.courier_id = ?
              AND d.status IN ('Assigned', 'Picked Up', 'Delivered')
            ORDER BY d.assigned_at DESC, d.delivery_id DESC
            """ + pagination,
            (courier_id, *parameters),
        ).fetchall()


def update_delivery_status(
    delivery_id: int,
    courier_id: int,
    new_status: str,
    database_path: DatabasePath = None,
) -> None:
    with connect_database(database_path) as connection:
        with connection:
            delivery = connection.execute(
                """
                SELECT status, order_id FROM deliveries
                WHERE delivery_id = ? AND courier_id = ?
                """,
                (delivery_id, courier_id),
            ).fetchone()
            if delivery is None:
                raise ValueError("Delivery not found for this courier.")
            if delivery["status"] == "Assigned" and new_status == "Picked Up":
                connection.execute(
                    """
                    UPDATE deliveries
                    SET status = 'Picked Up', picked_up_at = CURRENT_TIMESTAMP
                    WHERE delivery_id = ?
                    """,
                    (delivery_id,),
                )
                return
            if delivery["status"] == "Picked Up" and new_status == "Delivered":
                connection.execute(
                    """
                    UPDATE deliveries
                    SET status = 'Delivered', completed_at = CURRENT_TIMESTAMP
                    WHERE delivery_id = ?
                    """,
                    (delivery_id,),
                )
                connection.execute(
                    "UPDATE orders SET status = 'Completed' WHERE order_id = ?",
                    (delivery["order_id"],),
                )
                return
            raise ValueError(
                f"Cannot change delivery status from {delivery['status']} to {new_status}."
            )


def get_analytics(
    database_path: DatabasePath = None,
) -> dict[str, list[DatabaseRow]]:
    with connect_database(database_path) as connection:
        top_stores = connection.execute(
            """
            WITH delivered_orders AS (
                SELECT o.store_id,
                       COUNT(*) AS order_count,
                       SUM(o.total_amount) AS total_delivered_order_value
                FROM orders AS o
                JOIN deliveries AS d ON d.order_id = o.order_id
                WHERE o.status = 'Completed' AND d.status = 'Delivered'
                GROUP BY o.store_id
            ),
            ratings AS (
                SELECT store_id,
                       COUNT(*) AS review_count,
                       AVG(rating) AS average_rating
                FROM reviews
                WHERE order_id IS NOT NULL
                GROUP BY store_id
            )
            SELECT s.store_id, s.name,
                   COALESCE(r.review_count, 0) AS review_count,
                   r.average_rating,
                   COALESCE(v.order_count, 0) AS order_count,
                   COALESCE(v.total_delivered_order_value, 0) AS delivered_order_value
            FROM stores AS s
            LEFT JOIN ratings AS r ON r.store_id = s.store_id
            LEFT JOIN delivered_orders AS v ON v.store_id = s.store_id
            ORDER BY
                CASE WHEN r.average_rating IS NULL THEN 1 ELSE 0 END,
                r.average_rating DESC,
                delivered_order_value DESC
            """
        ).fetchall()

        popular_items = connection.execute(
            """
            SELECT 'Product' AS item_type, p.name AS item_name,
                   SUM(ol.quantity) AS times_ordered
            FROM order_lines AS ol
            JOIN orders AS o ON o.order_id = ol.order_id
            JOIN products AS p ON p.product_id = ol.product_id
            WHERE o.status <> 'Cancelled'
            GROUP BY p.product_id
            UNION ALL
            SELECT 'Extra' AS item_type, e.name AS item_name,
                   COUNT(*) AS times_ordered
            FROM order_line_extras AS ole
            JOIN order_lines AS ol ON ol.line_id = ole.line_id
            JOIN orders AS o ON o.order_id = ol.order_id
            JOIN extra_ingredients AS e ON e.extra_id = ole.extra_id
            WHERE o.status <> 'Cancelled'
            GROUP BY e.extra_id
            ORDER BY times_ordered DESC, item_type, item_name
            """
        ).fetchall()

        delivery_times = connection.execute(
            """
            SELECT c.courier_id, c.first_name || ' ' || c.last_name AS courier_name,
                   ROUND(AVG(
                       (julianday(d.completed_at) - julianday(d.picked_up_at)) * 24 * 60
                   ), 1) AS average_delivery_minutes,
                   COUNT(d.delivery_id) AS completed_deliveries
            FROM couriers AS c
            LEFT JOIN deliveries AS d
              ON d.courier_id = c.courier_id AND d.status = 'Delivered'
            GROUP BY c.courier_id
            ORDER BY average_delivery_minutes
            """
        ).fetchall()
        reviews = connection.execute(
            """
            SELECT r.order_id, s.name AS store_name,
                   c.first_name || ' ' || c.last_name AS customer_name,
                   r.rating, r.comment, r.review_date
            FROM reviews AS r
            JOIN customers AS c ON c.customer_id = r.customer_id
            JOIN stores AS s ON s.store_id = r.store_id
            WHERE r.order_id IS NOT NULL
            ORDER BY r.review_date DESC, r.review_id DESC
            """
        ).fetchall()
        return {
            "top_stores": top_stores,
            "popular_items": popular_items,
            "delivery_times": delivery_times,
            "reviews": reviews,
        }
