import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src import cli, services
from src.database import connect_database, initialize_database
from src.passwords import is_password_hash


class CustomerAccountTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "food_delivery.db"
        initialize_database(self.database_path)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_order_confirmation_reprompts_on_unrecognized_answer(self) -> None:
        answers = iter(["6", "y"])
        prompts = []
        output = io.StringIO()

        with (
            patch(
                "builtins.input",
                side_effect=lambda prompt="": prompts.append(prompt) or next(answers),
            ),
            contextlib.redirect_stdout(output),
        ):
            confirmed = cli._confirm_yes_no("Place an order at this store? (y/N): ")

        self.assertTrue(confirmed)
        self.assertEqual(
            prompts,
            [
                "Place an order at this store? (y/N): ",
                "Place an order at this store? (y/N): ",
            ],
        )
        self.assertIn("Please answer y or n.", output.getvalue())

    def test_seed_passwords_are_hashed_and_demo_login_works(self) -> None:
        with connect_database(self.database_path) as connection:
            row = connection.execute(
                "SELECT password FROM customers WHERE username = ?",
                ("customer_1",),
            ).fetchone()
        self.assertTrue(is_password_hash(row["password"]))
        self.assertIsNotNone(
            services.authenticate_customer("customer_1", "demo123", self.database_path)
        )
        self.assertIsNone(
            services.authenticate_customer("customer_1", "wrong-password", self.database_path)
        )

    def test_customer_menu_hides_review_order_id(self) -> None:
        inputs = iter(["abc", "customer_1", "asian", "y", "3", "1", "3", "Great", "0"])
        passwords = iter(["wrong-password", "demo123"])
        prompts = []
        looked_up_usernames = []
        output = io.StringIO()
        reviewable_order = {
            "order_id": 91001,
            "store_name": "Sakura Express",
            "completed_at": "2027-01-02 14:11:26",
        }
        get_customer = services.get_customer_by_username
        authenticate_customer = services.authenticate_customer

        with (
            patch.object(
                cli.services,
                "get_customer_by_username",
                side_effect=lambda username: (
                    looked_up_usernames.append(username)
                    or get_customer(username, self.database_path)
                ),
            ),
            patch.object(
                cli.services,
                "authenticate_customer",
                side_effect=lambda username, password: authenticate_customer(
                    username, password, self.database_path
                ),
            ),
            patch.object(
                cli.services,
                "get_reviewable_orders",
                return_value=[reviewable_order],
            ),
            patch.object(cli.services, "add_review") as add_review,
            patch(
                "builtins.input",
                side_effect=lambda prompt="": prompts.append(prompt) or next(inputs),
            ),
            patch("src.cli.getpass.getpass", side_effect=lambda _prompt="": next(passwords)),
            contextlib.redirect_stdout(output),
        ):
            cli.customer_menu()

        result = output.getvalue()
        self.assertEqual(
            prompts.count("Username (at least 5 characters; blank to go back): "),
            2,
        )
        self.assertEqual(looked_up_usernames, ["customer_1"])
        self.assertIn(
            "Username is too short. Please enter at least 5 characters.",
            result,
        )
        self.assertIn("Username exists, please enter the password!", result)
        self.assertIn("Password invalid, please enter the right password!", result)
        self.assertIn("Customer profile:", result)
        self.assertNotIn("Customer ID", result)
        self.assertIn("Please answer y or n.", result)
        self.assertNotIn("Customer selection cancelled.", result)
        self.assertNotIn("Order ID", result)
        self.assertNotIn("91001", result)
        self.assertIn("Thank you. Your review was submitted.", result)
        add_review.assert_called_once_with(1, 91001, 3, "Great")

    def test_customer_can_retry_username_after_invalid_password(self) -> None:
        inputs = iter(["customer_1", "customer_1", "y", "0"])
        passwords = iter(["wrong-password", "0", "demo123"])
        prompts = []
        looked_up_usernames = []
        output = io.StringIO()
        get_customer = services.get_customer_by_username
        authenticate_customer = services.authenticate_customer

        with (
            patch.object(
                cli.services,
                "get_customer_by_username",
                side_effect=lambda username: (
                    looked_up_usernames.append(username)
                    or get_customer(username, self.database_path)
                ),
            ),
            patch.object(
                cli.services,
                "authenticate_customer",
                side_effect=lambda username, password: authenticate_customer(
                    username, password, self.database_path
                ),
            ),
            patch(
                "builtins.input",
                side_effect=lambda prompt="": prompts.append(prompt) or next(inputs),
            ),
            patch(
                "src.cli.getpass.getpass",
                side_effect=lambda prompt="": prompts.append(prompt) or next(passwords),
            ),
            contextlib.redirect_stdout(output),
        ):
            cli.customer_menu()

        self.assertEqual(looked_up_usernames, ["customer_1", "customer_1"])
        self.assertEqual(
            prompts.count("Password (enter 0 to choose another username): "),
            3,
        )
        self.assertIn("Password invalid, please enter the right password!", output.getvalue())
        self.assertIn("Customer profile:", output.getvalue())

    def test_delivery_verification_shows_one_address_without_a_selection_prompt(self) -> None:
        addresses = [
            {
                "street": "Korinthou",
                "number": "120",
                "city": "Patras",
                "postal_code": "26221",
            },
            {
                "street": "Akti Dymaion",
                "number": "11",
                "city": "Rio",
                "postal_code": "26504",
            },
        ]
        prompts = []
        output = io.StringIO()

        with (
            patch(
                "builtins.input",
                side_effect=lambda prompt="": prompts.append(prompt) or "y",
            ),
            contextlib.redirect_stdout(output),
        ):
            selected_address = cli._choose_delivery_address(addresses)

        self.assertIs(selected_address, addresses[0])
        self.assertEqual(prompts, ["Use this delivery address? (Y/n): "])
        self.assertIn("Korinthou", output.getvalue())
        self.assertNotIn("Akti Dymaion", output.getvalue())
        self.assertNotIn("Choose a delivery address number", output.getvalue())

    def test_existing_plaintext_password_is_upgraded_on_startup(self) -> None:
        legacy_path = Path(self.temp_dir.name) / "legacy.db"
        with connect_database(legacy_path) as connection:
            connection.execute(
                """
                CREATE TABLE customers (
                    customer_id INTEGER PRIMARY KEY,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    username TEXT NOT NULL,
                    email TEXT NOT NULL,
                    password TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    plus_code TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                INSERT INTO customers
                    (customer_id, first_name, last_name, username, email,
                     password, phone, plus_code)
                VALUES (1, 'Eleni', 'Papadopoulou', 'eleni', 'eleni@example.edu',
                        'legacy-password', '555-0100', '849VCWC8+R9')
                """
            )
            connection.commit()

        initialize_database(legacy_path, seed_if_empty=False)
        with connect_database(legacy_path) as connection:
            row = connection.execute(
                "SELECT password FROM customers WHERE username = ?", ("eleni",)
            ).fetchone()
        self.assertTrue(is_password_hash(row["password"]))
        self.assertIsNotNone(
            services.authenticate_customer("eleni", "legacy-password", legacy_path)
        )

    def test_registration_hashes_password_and_saves_delivery_address(self) -> None:
        customer = services.register_customer(
            first_name="Ada",
            last_name="Lovelace",
            username="ada_l",
            email="ada@example.edu",
            password="long-demo-password",
            phone="+1 555 0100",
            plus_code="849VCWC8+R9",
            address={
                "city": "London",
                "street": "St James's Square",
                "number": "1",
                "postal_code": "SW1Y 4LB",
            },
            database_path=self.database_path,
        )
        self.assertEqual(customer["username"], "ada_l")
        self.assertIsNotNone(
            services.authenticate_customer(
                "ada_l", "long-demo-password", self.database_path
            )
        )
        with connect_database(self.database_path) as connection:
            row = connection.execute(
                "SELECT password FROM customers WHERE username = ?",
                ("ada_l",),
            ).fetchone()
            address_count = connection.execute(
                "SELECT COUNT(*) AS count FROM addresses WHERE customer_id = ?",
                (customer["customer_id"],),
            ).fetchone()["count"]
        self.assertTrue(is_password_hash(row["password"]))
        self.assertEqual(address_count, 1)

    def test_registration_rejects_usernames_shorter_than_five_characters(self) -> None:
        with self.assertRaisesRegex(ValueError, "Username must be 5-30 characters"):
            services.register_customer(
                first_name="Ada",
                last_name="Lovelace",
                username="abcd",
                email="ada@example.edu",
                password="long-demo-password",
                phone="+1 555 0100",
                plus_code="849VCWC8+R9",
                address={
                    "city": "London",
                    "street": "St James's Square",
                    "number": "1",
                    "postal_code": "SW1Y 4LB",
                },
                database_path=self.database_path,
            )

    def test_unknown_username_can_register_from_customer_menu(self) -> None:
        get_customer = services.get_customer_by_username
        register_customer = services.register_customer
        inputs = iter([
            "ada_l", "2", "Ada", "Lovelace", "customer_1", "abc", "ada_l",
            "ada@example.edu",
            "+1 555 0100", "St James's Square", "1", "SW1Y 4LB",
            "y", "0",
        ])
        passwords = iter(["long-demo-password", "long-demo-password"])
        prompts = []
        output = io.StringIO()

        def fake_input(prompt: str = "") -> str:
            prompts.append(prompt)
            return next(inputs)

        with (
            patch.object(
                cli.services,
                "get_customer_by_username",
                side_effect=lambda username: get_customer(username, self.database_path),
            ),
            patch.object(
                cli.services,
                "register_customer",
                side_effect=lambda **values: register_customer(
                    **values, database_path=self.database_path
                ),
            ),
            patch("builtins.input", side_effect=fake_input),
            patch("src.cli.getpass.getpass", side_effect=lambda _prompt="": next(passwords)),
            contextlib.redirect_stdout(output),
        ):
            cli.customer_menu()

        self.assertIn("No username found. Try again or sign up? (1/2): ", prompts)
        self.assertEqual(
            prompts.count(
                "Username (must be at least 5 characters; "
                "enter 0 to return to username): "
            ),
            3,
        )
        self.assertIn(
            "This username is already used by another customer. "
            "Please enter another one!",
            output.getvalue(),
        )
        self.assertIn(
            "Username is too short. Please enter at least 5 characters.",
            output.getvalue(),
        )
        self.assertIn("Profile created successfully.", output.getvalue())
        self.assertIn("Ada Lovelace", output.getvalue())
        self.assertNotIn("City (enter 0 to return to username): ", prompts)
        with connect_database(self.database_path) as connection:
            row = connection.execute(
                "SELECT city FROM addresses WHERE customer_id = "
                "(SELECT customer_id FROM customers WHERE username = ?)",
                ("ada_l",),
            ).fetchone()
        self.assertEqual(row["city"], "Patras")

    def test_registration_can_return_to_username_prompt(self) -> None:
        get_customer = services.get_customer_by_username
        inputs = iter(["new_customer", "2", "Ada", "0", ""])
        prompts = []
        output = io.StringIO()

        def fake_input(prompt: str = "") -> str:
            prompts.append(prompt)
            return next(inputs)

        with (
            patch.object(
                cli.services,
                "get_customer_by_username",
                side_effect=lambda username: get_customer(username, self.database_path),
            ),
            patch("builtins.input", side_effect=fake_input),
            contextlib.redirect_stdout(output),
        ):
            cli.customer_menu()

        self.assertIn("Last name (enter 0 to return to username): ", prompts)
        self.assertNotIn("Profile created successfully.", output.getvalue())
        self.assertTrue(output.getvalue().endswith("Create a customer profile\n\n"))
        self.assertIsNone(
            get_customer("ada", self.database_path)
        )


class CourierMenuTests(unittest.TestCase):
    def test_courier_number_maps_to_internal_id_for_my_deliveries(self) -> None:
        couriers = [
            {"courier_id": 701, "first_name": "Petros", "last_name": "Ioannou"},
            {"courier_id": 902, "first_name": "Maria", "last_name": "Georgiou"},
        ]
        inputs = iter(["2", "2", "0"])
        output = io.StringIO()
        with (
            patch.object(cli.services, "list_couriers", return_value=couriers),
            patch.object(cli.services, "get_courier_deliveries", return_value=[]) as deliveries,
            patch("builtins.input", side_effect=lambda _prompt="": next(inputs)),
            contextlib.redirect_stdout(output),
        ):
            cli.courier_menu()

        deliveries.assert_called_once_with(902)
        self.assertNotIn("Courier ID", output.getvalue())
        self.assertNotIn("902", output.getvalue())

    def test_blank_courier_number_returns_without_number_error(self) -> None:
        prompts = []
        output = io.StringIO()
        couriers = [
            {"courier_id": 1, "first_name": "Petros", "last_name": "Ioannou"}
        ]

        with (
            patch.object(cli.services, "list_couriers", return_value=couriers),
            patch(
                "builtins.input",
                side_effect=lambda prompt="": prompts.append(prompt) or "",
            ),
            contextlib.redirect_stdout(output),
        ):
            cli.courier_menu()

        self.assertEqual(
            prompts,
            ["Choose a courier number (blank to go back): "],
        )
        self.assertNotIn("Enter a whole number.", output.getvalue())


if __name__ == "__main__":
    unittest.main()
