"""Small terminal interface for customer, store, courier, and admin demos."""

from collections.abc import Callable
import getpass
from pathlib import Path
import sqlite3
from typing import Any

import libsql

from . import services
from .database import DatabasePath


def _database_options(database_path: DatabasePath) -> dict[str, str | Path]:
    return {} if database_path is None else {"database_path": database_path}


def _show_rows(rows: list[Any], columns: list[tuple[str, str]]) -> None:
    if not rows:
        print("\nNo records found.\n")
        return

    monetary_fields = {
        "current_price",
        "delivered_order_value",
        "min_order",
        "total_amount",
        "unit_price_snapshot",
    }

    def display_value(key: str, value: Any) -> str:
        if value is None:
            return "N/A"
        if isinstance(value, (int, float)):
            formatted = f"{value:.2f}"
            if key in monetary_fields:
                return formatted
            if isinstance(value, float):
                return formatted.rstrip("0").rstrip(".")
        return str(value)

    widths = [
        max(len(header), *(len(display_value(key, row[key])) for row in rows))
        for header, key in columns
    ]
    border = "+" + "+".join("-" * (width + 2) for width in widths) + "+"

    print()
    print(border)
    print("| " + " | ".join(
        header.ljust(widths[index])
        for index, (header, _) in enumerate(columns)
    ) + " |")
    print(border)
    for row in rows:
        print("| " + " | ".join(
            display_value(key, row[key]).ljust(widths[index])
            for index, (_, key) in enumerate(columns)
        ) + " |")
    print(border)
    print()


def _read_int(prompt: str) -> int:
    while True:
        try:
            return int(input(prompt).strip())
        except ValueError:
            print("Enter a whole number.")


def _read_payment_method() -> str | None:
    prompt = (
        "Payment method (cash/card; press Enter or 0 to return to customer menu): "
    )
    while True:
        payment_method = input(prompt).strip().lower()
        if payment_method in {"cash", "card"}:
            return payment_method
        if payment_method in {"", "0"}:
            return None


def _confirm_yes_no(prompt: str, *, default: bool = False) -> bool:
    while True:
        response = input(prompt).strip().lower()
        if response in {"y", "yes"}:
            return True
        if response in {"n", "no"} or not response:
            return default
        print("Please answer y or n.")


def _choose_row(
    rows: list[Any],
    prompt: str,
    key: str,
    columns: list[tuple[str, str]] | None = None,
    blank_to_cancel: bool = False,
) -> Any | None:
    if not rows:
        print("No records found.")
        return None
    _show_rows(rows, columns or [(str(key).replace("_", " ").title(), key)])
    if blank_to_cancel:
        while True:
            raw_selection = input(prompt).strip()
            if not raw_selection:
                return None
            try:
                selected = int(raw_selection)
                break
            except ValueError:
                print("Enter a whole number or leave blank to go back.")
    else:
        selected = _read_int(prompt)
    row = next((row for row in rows if row[key] == selected), None)
    if row is None:
        label = " ".join(
            part.upper() if part == "id" else part.title()
            for part in key.split("_")
        )
        print(f"{label} {selected} was not found in the listed records.")
    return row


def _choose_indexed_row(
    rows: list[Any],
    prompt: str,
    columns: list[tuple[str, str]],
    choice_numbers: list[int] | None = None,
    zero_to_cancel: bool = False,
    choice_label: str = "No.",
) -> Any | None:
    if not rows:
        print("No records found.")
        return None

    if choice_numbers is None:
        choice_numbers = list(range(1, len(rows) + 1))
    if (
        len(choice_numbers) != len(rows)
        or len(set(choice_numbers)) != len(rows)
        or any(number < 1 for number in choice_numbers)
    ):
        raise ValueError("Each row must have a unique positive choice number.")

    numbered_rows = [
        {"choice": number, **dict(row)}
        for number, row in zip(choice_numbers, rows)
    ]
    rows_by_choice = dict(zip(choice_numbers, rows))
    _show_rows(numbered_rows, [(choice_label, "choice"), *columns])
    listed_numbers = ", ".join(str(number) for number in choice_numbers)
    while True:
        selected = input(prompt).strip()
        if not selected or (zero_to_cancel and selected == "0"):
            return None
        try:
            choice = int(selected)
        except ValueError:
            print("Enter a listed number, or press Enter to go back.")
            continue
        if choice in rows_by_choice:
            return rows_by_choice[choice]
        print(f"Choose one of the listed numbers ({listed_numbers}), or press Enter to go back.")


def _choose_delivery_address(addresses: list[Any]) -> Any | None:
    if not addresses:
        print("This customer has no saved delivery addresses.")
        return None

    address_columns = [
        ("Street", "street"), ("Number", "number"),
        ("City", "city"), ("Postal code", "postal_code"),
    ]

    print("\nAddress verification")
    print("This saved address is linked to the selected customer.")
    address = addresses[0]
    _show_rows([address], address_columns)
    while True:
        confirmation = input("Use this delivery address? (Y/n): ").strip().lower()
        if confirmation in {"", "y", "yes"}:
            print("Address verified and confirmed for delivery.")
            return address
        if confirmation in {"n", "no"}:
            print("Address not confirmed. Returning to the customer menu.")
            return None
        print("Enter Y to confirm or N to cancel.")


def _with_errors(action: Callable[[], None]) -> None:
    try:
        action()
    except (ValueError, KeyError, sqlite3.Error, libsql.Error) as error:
        print(f"Could not complete that action: {error}")


def _show_page_separator() -> None:
    print("\n" + "-" * 80 + "\n")


def _show_customer_product_menu(products: list[dict[str, Any]]) -> None:
    numbered_products = []
    for number, product in enumerate(products, start=1):
        extras = product["extras"]
        numbered_products.append({
            "number": number,
            "name": product["name"],
            "category": product["category"],
            "price": f"{float(product['current_price']):.2f}",
            "discount": f"{float(product['discount']):g}%",
            "extras": f"{len(extras)} available" if extras else "-",
        })
    _show_rows(numbered_products, [
        ("#", "number"), ("Name", "name"), ("Category", "category"),
        ("Price", "price"), ("Discount", "discount"), ("Extras", "extras"),
    ])


def _read_required_text(prompt: str, instruction: str | None = None) -> str | None:
    prompt_instruction = "enter 0 to return to username"
    if instruction is not None:
        prompt_instruction = f"{instruction}; {prompt_instruction}"
    while True:
        value = input(f"{prompt} ({prompt_instruction}): ").strip()
        if value == "0":
            return None
        if value:
            return value
        print("This field is required. Enter 0 to return to username.")


def _register_customer(database_path: DatabasePath = None) -> Any | None:
    print("\nCreate a customer profile")
    first_name = _read_required_text("First name")
    if first_name is None:
        return None
    last_name = _read_required_text("Last name")
    if last_name is None:
        return None
    while True:
        username = _read_required_text(
            "Username",
            instruction="must be at least 5 characters",
        )
        if username is None:
            return None
        if len(username) < 5:
            print("Username is too short. Please enter at least 5 characters.")
            continue
        if services.get_customer_by_username(
            username, **_database_options(database_path)
        ) is None:
            break
        print(
            "This username is already used by another customer. "
            "Please enter another one!"
        )
    email = _read_required_text("Email")
    if email is None:
        return None
    phone = _read_required_text("Phone number")
    if phone is None:
        return None

    while True:
        password = getpass.getpass(
            "Password (at least 8 characters; enter 0 to return to username): "
        )
        if password == "0":
            return None
        if not password:
            print("Password is required. Enter 0 to return to username.")
            continue
        if len(password) < 8:
            print("Password must contain at least 8 characters.")
            continue
        password_confirmation = getpass.getpass(
            "Confirm password (enter 0 to return to username): "
        )
        if password_confirmation == "0":
            return None
        if not password_confirmation:
            print("Password confirmation is required. Enter 0 to return to username.")
            continue
        if password != password_confirmation:
            print("Passwords do not match. Try again.")
            continue
        break

    print("\nAdd your first delivery address in Patras")
    address: dict[str, str] = {"city": "Patras"}
    for field, prompt in (
        ("street", "Street"),
        ("number", "Street number"),
        ("postal_code", "Postal code"),
    ):
        value = _read_required_text(prompt)
        if value is None:
            return None
        address[field] = value

    try:
        customer = services.register_customer(
            first_name=first_name,
            last_name=last_name,
            username=username,
            email=email,
            password=password,
            phone=phone,
            plus_code="",
            address=address,
            **_database_options(database_path),
        )
    except (ValueError, sqlite3.Error, libsql.Error) as error:
        print(f"Could not create profile: {error}")
        return None

    print("Profile created successfully.")
    return customer


def _collect_order_items(
    products: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    items = []
    products_by_number = dict(enumerate(products, start=1))
    if not products_by_number:
        print("No products are available at this store.")
        return items

    while True:
        raw_product_number = input(
            "Product number (press Enter or 0 to finish): "
        ).strip()
        if not raw_product_number or raw_product_number == "0":
            break
        try:
            product_number = int(raw_product_number)
        except ValueError:
            print("Enter a whole product number or press Enter to finish.")
            continue
        product = products_by_number.get(product_number)
        if product is None:
            print(f"Choose a product number from 1 to {len(products_by_number)}.")
            continue
        product_id = int(product["product_id"])

        while True:
            quantity = _read_int("Quantity: ")
            if quantity > 0:
                break
            print("Quantity must be a positive whole number.")

        available_extras = product["extras"]
        customized_items = []
        remaining_quantity = quantity
        if available_extras:
            extras_by_number = dict(enumerate(available_extras, start=1))
            numbered_extras = [
                {
                    "number": number,
                    "name": extra["name"],
                    "price": f"{float(extra['current_price']):.2f}",
                }
                for number, extra in extras_by_number.items()
            ]
            _show_rows(numbered_extras, [
                ("#", "number"), ("Name", "name"), ("Price", "price"),
            ])
            if quantity > 1:
                print(
                    "Choose extras and a quantity for each combination. "
                    "Press Enter when done; remaining servings will have no extras."
                )
            available_options = ", ".join(
                f"{number} ({extra['name']})"
                for number, extra in extras_by_number.items()
            )
            while True:
                if quantity == 1:
                    extras_prompt = (
                        "Extras (numbers separated by commas; Enter for none): "
                    )
                else:
                    remaining_word = (
                        "serving" if remaining_quantity == 1 else "servings"
                    )
                    extras_prompt = (
                        f"Extras for the remaining {remaining_quantity} "
                        f"{remaining_word} "
                        "(numbers separated by commas; Enter when done): "
                    )
                raw_extras = input(extras_prompt).strip()
                if not raw_extras:
                    break
                try:
                    selected_numbers = [
                        int(value.strip())
                        for value in raw_extras.split(",")
                    ]
                except ValueError:
                    print("Enter extra numbers separated by commas, such as 1,2.")
                    continue
                if len(set(selected_numbers)) != len(selected_numbers):
                    print("Choose each extra number only once.")
                    continue
                if any(number not in extras_by_number for number in selected_numbers):
                    print(f"Choose extras from the list: {available_options}.")
                    continue
                selected_extra_ids = [
                    int(extras_by_number[number]["extra_id"])
                    for number in selected_numbers
                ]
                selected_extra_names = ", ".join(
                    str(extras_by_number[number]["name"])
                    for number in selected_numbers
                )

                if remaining_quantity == 1:
                    customized_quantity = 1
                else:
                    while True:
                        remaining_word = (
                            "serving" if remaining_quantity == 1 else "servings"
                        )
                        raw_customized_quantity = input(
                            f"How many of the remaining {remaining_quantity} "
                            f"{remaining_word} should "
                            f"include {selected_extra_names}? "
                            f"(1-{remaining_quantity}): "
                        ).strip()
                        try:
                            customized_quantity = int(raw_customized_quantity)
                        except ValueError:
                            print(f"Enter a number from 1 to {remaining_quantity}.")
                            continue
                        if 1 <= customized_quantity <= remaining_quantity:
                            break
                        print(f"Enter a number from 1 to {remaining_quantity}.")

                customized_items.extend(
                    {
                        "product_id": product_id,
                        "quantity": 1,
                        "extra_ids": selected_extra_ids,
                    }
                    for _ in range(customized_quantity)
                )
                serving_word = "serving" if customized_quantity == 1 else "servings"
                print(
                    f"Added {customized_quantity} {serving_word} with "
                    f"{selected_extra_names}."
                )
                remaining_quantity -= customized_quantity
                if not remaining_quantity:
                    break

        if customized_items and remaining_quantity:
            remaining_word = "serving" if remaining_quantity == 1 else "servings"
            print(
                f"The remaining {remaining_quantity} {remaining_word} "
                "will have no extras."
            )
        items.extend(customized_items)
        if remaining_quantity:
            items.append({
                "product_id": product_id,
                "quantity": remaining_quantity,
                "extra_ids": [],
            })
        print()

    return items


def customer_menu(database_path: DatabasePath = None) -> None:
    customer = None
    while customer is None:
        username = input(
            "Username (at least 5 characters; blank to go back): "
        ).strip()
        if not username:
            return
        if len(username) < 5:
            print("Username is too short. Please enter at least 5 characters.")
            continue
        existing_customer = services.get_customer_by_username(
            username, **_database_options(database_path)
        )
        if existing_customer is None:
            choice = input(
                "No username found. Try again or sign up? (1/2): "
            ).strip()
            if choice == "2":
                customer = _register_customer(database_path)
                if customer is None:
                    print()
            elif choice != "1":
                print("Enter 1 to try another username or 2 to sign up.")
            continue

        print("Username exists, please enter the password!")
        while customer is None:
            password = getpass.getpass(
                "Password (enter 0 to choose another username): "
            )
            if password == "0":
                break
            customer = services.authenticate_customer(
                username, password, **_database_options(database_path)
            )
            if customer is None:
                print("Password invalid, please enter the right password!")

    print("\nCustomer profile:")
    _show_rows([customer], [
        ("Username", "username"), ("Name", "customer_name"), ("Email", "email"),
    ])
    if not _confirm_yes_no("Is this you? Continue as this customer? (y/n): "):
        print("Customer selection cancelled.")
        return

    while True:
        _show_page_separator()
        print("Customer menu")
        print(
            "1) Browse stores  2) View order history  3) Review delivered order\n"
            "4) Cancel pending order  5) Delete my review  0) Back"
        )
        choice = input("\nSelect an option: ").strip()
        if choice == "0":
            return
        if choice == "1":
            available_stores = services.list_stores(
                **_database_options(database_path)
            )
            cuisines = sorted({store["cuisine_category"] for store in available_stores})
            print(f"Available cuisines: {', '.join(cuisines) if cuisines else 'None'}")
            cuisine = input("Cuisine filter (blank for all): ").strip() or None
            stores = services.list_stores(
                cuisine, **_database_options(database_path)
            )
            store = _choose_indexed_row(stores, "Choose a store number (blank to go back): ", [
                ("Name", "name"),
                ("Cuisine", "cuisine_category"), ("Min order", "min_order"),
            ], choice_label="#")
            if store is None:
                continue
            store_id = store["store_id"]
            menu = services.get_store_menu_with_extras(
                store_id, **_database_options(database_path)
            )
            _show_customer_product_menu(menu)
            if not menu:
                continue
            if not _confirm_yes_no("Place an order at this store? (y/N): "):
                _show_page_separator()
                continue
            items = _collect_order_items(menu)
            addresses = services.get_customer_addresses(
                customer["customer_id"], **_database_options(database_path)
            )
            address = _choose_delivery_address(addresses)
            if address is None:
                continue
            payment_method = _read_payment_method()
            if payment_method is None:
                print("Order cancelled. Returning to the customer menu.")
                continue
            notes = input("Order notes (optional): ").strip()

            def place() -> None:
                order_id = services.place_order(
                    customer["customer_id"],
                    store_id,
                    address["address_id"],
                    items,
                    payment_method,
                    notes=notes,
                    **_database_options(database_path),
                )
                print(f"Order #{order_id} placed. It is now Pending.")

            _with_errors(place)
        elif choice == "2":
            history = services.get_order_history(
                customer["customer_id"], **_database_options(database_path)
            )
            _show_rows(history, [
                ("Order ID", "order_id"), ("Store", "store_name"),
                ("Date", "order_date"), ("Status", "status"),
                ("Total", "total_amount"), ("Delivery address", "delivery_address_snapshot"),
            ])
        elif choice == "3":
            orders = services.get_reviewable_orders(
                customer["customer_id"], **_database_options(database_path)
            )
            order = _choose_indexed_row(
                orders,
                "Choose a delivered order to review (0 or blank to go back): ",
                [("Order ID", "order_id"), ("Store", "store_name"), ("Delivered at", "completed_at")],
                zero_to_cancel=True,
            )
            if order is None:
                continue
            raw_rating = input("Rating from 1 to 5 (press Enter to cancel): ").strip()
            if not raw_rating:
                print("Review cancelled.")
                continue
            try:
                rating = int(raw_rating)
                if not 1 <= rating <= 5:
                    raise ValueError
            except ValueError:
                print("Rating must be a whole number from 1 to 5.")
                continue
            comment = input("Comment (optional): ").strip()

            def submit_review() -> None:
                services.add_review(
                    customer["customer_id"], order["order_id"], rating, comment,
                    **_database_options(database_path),
                )
                print(f"Thank you. Your review for order #{order['order_id']} was submitted.")

            _with_errors(submit_review)
        elif choice == "4":
            pending_orders = [
                order
                for order in services.get_order_history(
                    customer["customer_id"], **_database_options(database_path)
                )
                if order["status"] == "Pending"
            ]
            order = _choose_indexed_row(
                pending_orders,
                "Choose a pending order to cancel (blank to go back): ",
                [
                    ("Order ID", "order_id"), ("Store", "store_name"),
                    ("Date", "order_date"), ("Total", "total_amount"),
                ],
                zero_to_cancel=True,
            )
            if order is not None and _confirm_yes_no(
                f"Delete pending order #{order['order_id']} and its records? (y/N): "
            ):
                def cancel_order() -> None:
                    services.cancel_pending_order(
                        order["order_id"], customer["customer_id"],
                        **_database_options(database_path),
                    )
                    print(f"Pending order #{order['order_id']} was deleted.")

                _with_errors(cancel_order)
        elif choice == "5":
            reviews = services.get_customer_reviews(
                customer["customer_id"], **_database_options(database_path)
            )
            review = _choose_indexed_row(
                reviews,
                "Choose a review to delete (blank to go back): ",
                [
                    ("Review ID", "review_id"), ("Store", "store_name"),
                    ("Order ID", "order_id"), ("Rating", "rating"),
                    ("Comment", "comment"),
                ],
                zero_to_cancel=True,
            )
            if review is not None and _confirm_yes_no(
                f"Delete review #{review['review_id']}? (y/N): "
            ):
                def remove_review() -> None:
                    services.delete_review(
                        review["review_id"], customer["customer_id"],
                        **_database_options(database_path),
                    )
                    print(f"Review #{review['review_id']} was deleted.")

                _with_errors(remove_review)
        else:
            print("Choose an option from 0 to 5.")


def store_menu(database_path: DatabasePath = None) -> None:
    stores = services.list_stores(**_database_options(database_path))
    store = _choose_indexed_row(
        stores,
        "Choose a store number (blank to go back): ",
        [
            ("Name", "name"), ("Cuisine", "cuisine_category"),
            ("Min order", "min_order"),
        ],
    )
    if store is None:
        return
    store_id = store["store_id"]

    while True:
        _show_page_separator()
        print(
            "Store: 1) Incoming orders  2) Advance order status\n"
            "       3) Update product price  4) Delete unused product  0) Back"
        )
        choice = input("> ").strip()
        if choice == "0":
            return
        if choice == "1":
            orders = services.get_store_orders(
                store_id, **_database_options(database_path)
            )
            numbered_orders = [
                {"number": number, **dict(order)}
                for number, order in enumerate(orders, start=1)
            ]
            _show_rows(numbered_orders, [
                ("#", "number"), ("Customer", "customer_name"),
                ("Date", "order_date"), ("Status", "status"), ("Total", "total_amount"),
                ("Notes", "notes"),
            ])
            for number, order in enumerate(orders, start=1):
                print(f"Items in order #{number}:")
                _show_rows(services.get_order_items(
                    order["order_id"], **_database_options(database_path)
                ), [
                    ("Product", "product_name"), ("Qty", "quantity"),
                    ("Unit price", "unit_price_snapshot"), ("Extras", "extras"),
                ])
        elif choice == "2":
            orders = services.get_store_orders(
                store_id, **_database_options(database_path)
            )
            order = _choose_indexed_row(
                orders,
                "Choose an order number (blank to go back): ",
                [
                    ("Customer", "customer_name"), ("Date", "order_date"),
                    ("Status", "status"), ("Total", "total_amount"),
                ],
                choice_label="#",
            )
            if order is None:
                continue
            next_status = {"Pending": "Preparing", "Preparing": "Ready"}.get(order["status"])
            if next_status is None:
                print("The selected order is already Ready.")
                continue
            print(f"Next status for selected order: {next_status}")
            confirmation = input("Apply this status? (Y/n): ").strip().lower()
            if confirmation in {"", "y", "yes"}:
                _with_errors(
                    lambda: services.update_order_status(
                        store_id, order["order_id"], next_status,
                        **_database_options(database_path),
                    )
                )
        elif choice == "3":
            menu = services.get_store_menu(
                store_id, **_database_options(database_path)
            )
            product = _choose_indexed_row(
                menu,
                "Choose a product number (blank or 0 to cancel): ",
                [
                    ("Product", "name"), ("Category", "category"),
                    ("Price", "current_price"),
                ],
                zero_to_cancel=True,
                choice_label="#",
            )
            if product is None:
                print("Price update cancelled.")
                continue

            raw_price = input("New price (press Enter to cancel): ").strip()
            if not raw_price:
                print("Price update cancelled.")
                continue
            try:
                new_price = float(raw_price)
                if new_price < 0:
                    raise ValueError
            except ValueError:
                print("Enter a non-negative price, or press Enter to cancel.")
                continue
            _with_errors(
                lambda: services.update_product_price(
                    store_id, product["product_id"], new_price,
                    **_database_options(database_path),
                )
            )
        elif choice == "4":
            products = services.get_store_menu(
                store_id, **_database_options(database_path)
            )
            product = _choose_indexed_row(
                products,
                "Choose a product to delete (blank to go back): ",
                [
                    ("Product", "name"), ("Category", "category"),
                    ("Price", "current_price"),
                ],
                zero_to_cancel=True,
                choice_label="#",
            )
            if product is not None and _confirm_yes_no(
                f"Delete {product['name']}? Products in past orders cannot be deleted. (y/N): "
            ):
                def remove_product() -> None:
                    services.delete_product(
                        product["product_id"], store_id,
                        **_database_options(database_path),
                    )
                    print(f"Product {product['name']} was deleted.")

                _with_errors(remove_product)
        else:
            print("Choose an option from 0 to 4.")


def courier_menu(database_path: DatabasePath = None) -> None:
    couriers = services.list_couriers(**_database_options(database_path))
    courier = _choose_row(
        couriers,
        "Enter courier ID (blank to go back): ",
        "courier_id",
        [
            ("Courier ID", "courier_id"),
            ("First name", "first_name"),
            ("Last name", "last_name"),
        ],
        blank_to_cancel=True,
    )
    if courier is None:
        return
    courier_id = courier["courier_id"]
    while True:
        _show_page_separator()
        print("Courier: 1) Ready deliveries  2) My deliveries  3) Assign delivery")
        print("         4) Mark picked up  5) Mark delivered  0) Back")
        choice = input("> ").strip()
        if choice == "0":
            return
        if choice == "1":
            _show_rows(services.list_ready_deliveries(
                **_database_options(database_path)
            ), [
                ("Delivery ID", "delivery_id"), ("Order ID", "order_id"),
                ("Store", "store_name"), ("Address", "delivery_address_snapshot"),
            ])
        elif choice == "2":
            _show_rows(services.get_courier_deliveries(
                courier_id, **_database_options(database_path)
            ), [
                ("Delivery ID", "delivery_id"), ("Order ID", "order_id"),
                ("Status", "status"), ("Store", "store_name"),
                ("Address", "delivery_address_snapshot"),
            ])
        elif choice == "3":
            deliveries = services.list_ready_deliveries(
                **_database_options(database_path)
            )
            delivery = _choose_indexed_row(
                deliveries,
                "Choose a delivery number to assign (blank to cancel): ",
                [
                    ("Delivery ID", "delivery_id"), ("Order ID", "order_id"),
                    ("Store", "store_name"), ("Address", "delivery_address_snapshot"),
                ],
            )
            if delivery is not None:
                def assign() -> None:
                    services.assign_delivery(
                        delivery["delivery_id"], courier_id,
                        **_database_options(database_path),
                    )
                    print(f"Success: Delivery #{delivery['delivery_id']} assigned to you.")

                _with_errors(assign)
        elif choice in {"4", "5"}:
            new_status = "Picked Up" if choice == "4" else "Delivered"
            current_status = "Assigned" if choice == "4" else "Picked Up"
            eligible_deliveries = [
                delivery
                for delivery in services.get_courier_deliveries(
                    courier_id, **_database_options(database_path)
                )
                if delivery["status"] == current_status
            ]
            delivery = _choose_indexed_row(
                eligible_deliveries,
                f"Choose a delivery to mark {new_status.lower()} (blank to cancel): ",
                [
                    ("Delivery ID", "delivery_id"), ("Order ID", "order_id"),
                    ("Store", "store_name"), ("Address", "delivery_address_snapshot"),
                ],
            )
            if delivery is None:
                continue
            delivery_id = delivery["delivery_id"]

            def update_status() -> None:
                services.update_delivery_status(
                    delivery_id, courier_id, new_status,
                    **_database_options(database_path),
                )
                if new_status == "Delivered":
                    print(
                        f"Success: Delivery #{delivery_id} delivered; its order is now Completed."
                    )
                else:
                    print(f"Success: Delivery #{delivery_id} marked as picked up.")

            _with_errors(update_status)
        else:
            print("Choose an option from 0 to 5.")


def analytics_menu(database_path: DatabasePath = None) -> None:
    analytics = services.get_analytics(**_database_options(database_path))
    print("\nStore ratings and delivered order value (gross; includes service and delivery fees)")
    _show_rows(analytics["top_stores"], [
        ("Store", "name"), ("Avg rating", "average_rating"),
        ("Delivered value", "delivered_order_value"),
    ])
    print("\nMost popular products and extras")
    _show_rows(analytics["popular_items"], [
        ("Type", "item_type"), ("Item", "item_name"), ("Times ordered", "times_ordered"),
    ])
    print("\nAverage delivery time by courier")
    _show_rows(analytics["delivery_times"], [
        ("Courier", "courier_name"), ("Avg minutes", "average_delivery_minutes"),
        ("Completed", "completed_deliveries"),
    ])
    print("\nCustomer reviews and comments")
    _show_rows(analytics["reviews"], [
        ("Order ID", "order_id"), ("Store", "store_name"),
        ("Customer", "customer_name"), ("Rating", "rating"),
        ("Comment", "comment"), ("Date", "review_date"),
    ])


def reset_demo_database(database_path: DatabasePath = None) -> None:
    from .database import reset_database

    print("\nReset the database to its original seed data?")
    print("This removes all orders, reviews, deliveries, and user-created changes.")
    confirmation = input("Reset database to seed data? (y/N): ").strip().lower()
    if confirmation not in {"y", "yes"}:
        print("Database reset cancelled.")
        return
    reset_database(database_path)
    print("Success: Database restored to its original seed data.")


def run_cli(database_path: DatabasePath = None) -> None:
    while True:
        _show_page_separator()
        print("Food Delivery Platform")
        print("=" * 40)
        print("1) Customer  2) Store  3) Courier  4) Analytics/Admin")
        print("5) Reset database to seed data  0) Exit")
        choice = input("\nSelect a role: ").strip()
        if choice == "0":
            print("Goodbye.")
            return
        if database_path is None:
            actions: dict[str, Callable[[], None]] = {
                "1": customer_menu,
                "2": store_menu,
                "3": courier_menu,
                "4": analytics_menu,
                "5": reset_demo_database,
            }
        else:
            actions = {
                "1": lambda: customer_menu(database_path),
                "2": lambda: store_menu(database_path),
                "3": lambda: courier_menu(database_path),
                "4": lambda: analytics_menu(database_path),
                "5": lambda: reset_demo_database(database_path),
            }
        action = actions.get(choice)
        if action is None:
            print("Choose an option from 0 to 5.")
            continue
        _show_page_separator()
        try:
            action()
        except (ValueError, KeyError, sqlite3.Error, libsql.Error) as error:
            print(f"Could not complete that action: {error}")
