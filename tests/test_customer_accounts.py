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

    def test_unknown_username_can_register_from_customer_menu(self) -> None:
        get_customer = services.get_customer_by_username
        register_customer = services.register_customer
        inputs = iter([
            "ada_l", "2", "Ada", "Lovelace", "ada_l", "ada@example.edu",
            "+1 555 0100", "London", "St James's Square", "1", "SW1Y 4LB",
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
        self.assertIn("Profile created successfully.", output.getvalue())
        self.assertIn("Ada Lovelace", output.getvalue())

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
        self.assertIsNone(
            get_customer("ada", self.database_path)
        )


if __name__ == "__main__":
    unittest.main()
