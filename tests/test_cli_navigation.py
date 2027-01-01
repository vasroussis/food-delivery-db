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

    def test_store_and_product_selection_hide_database_ids(self) -> None:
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

        store_rows = [{
            "store_id": "internal-store",
            "name": "Demo Store",
            "cuisine_category": "Burgers",
            "min_order": 5.0,
        }]
        products = [
            {
                "product_id": 202,
                "name": "Alpha Burger",
                "category": "Burgers",
                "current_price": 10.0,
            },
            {
                "product_id": 101,
                "name": "Beta Burger",
                "category": "Burgers",
                "current_price": 9.5,
            },
        ]
        product_inputs = iter(["1", "3", "2", "12.50", "4", "1", "y", "0"])
        product_output = io.StringIO()
        with (
            patch.object(cli.services, "list_stores", return_value=store_rows),
            patch.object(cli.services, "get_store_menu", return_value=products),
            patch.object(cli.services, "update_product_price") as update_price,
            patch.object(cli.services, "delete_product") as delete_product,
            patch(
                "builtins.input",
                side_effect=lambda _prompt="": next(product_inputs),
            ),
            contextlib.redirect_stdout(product_output),
        ):
            cli.store_menu()

        update_price.assert_called_once_with("internal-store", 101, 12.5)
        delete_product.assert_called_once_with(202, "internal-store")
        self.assertIn("| #", product_output.getvalue())
        self.assertNotIn("Product ID", product_output.getvalue())
        self.assertNotIn("101", product_output.getvalue())
        self.assertNotIn("202", product_output.getvalue())

        orders = [
            {
                "order_id": 76001,
                "customer_name": "Anna Vasilaki",
                "order_date": "2027-01-01",
                "status": "Ready",
                "total_amount": 12.5,
                "notes": "",
            },
            {
                "order_id": 88002,
                "customer_name": "Eleni Papadopoulou",
                "order_date": "2027-01-02",
                "status": "Pending",
                "total_amount": 14.0,
                "notes": "",
            },
        ]
        order_inputs = iter(["1", "1", "2", "2", "y", "0"])
        order_prompts = []
        order_output = io.StringIO()

        def fake_order_input(prompt: str = "") -> str:
            order_prompts.append(prompt)
            return next(order_inputs)

        with (
            patch.object(cli.services, "list_stores", return_value=store_rows),
            patch.object(cli.services, "get_store_orders", return_value=orders),
            patch.object(cli.services, "get_order_items", return_value=[]),
            patch.object(cli.services, "update_order_status") as update_status,
            patch("builtins.input", side_effect=fake_order_input),
            contextlib.redirect_stdout(order_output),
        ):
            cli.store_menu()

        update_status.assert_called_once_with("internal-store", 88002, "Preparing")
        self.assertIn("Items in order #1:", order_output.getvalue())
        self.assertIn("Items in order #2:", order_output.getvalue())
        self.assertIn(
            "Choose an order number (blank to go back): ",
            order_prompts,
        )
        self.assertNotIn("Order ID", order_output.getvalue())
        self.assertNotIn("76001", order_output.getvalue())
        self.assertNotIn("88002", order_output.getvalue())

        courier_rows = [{
            "courier_id": 70001,
            "first_name": "Iris",
            "last_name": "Kouris",
        }]
        ready_delivery = {
            "delivery_id": 89001,
            "order_id": 88002,
            "store_name": "Sakura Express",
            "delivery_address_snapshot": "Korinthou 120, Patras, 26221",
        }
        assigned_delivery = {**ready_delivery, "status": "Assigned"}
        picked_up_delivery = {**ready_delivery, "status": "Picked Up"}
        courier_inputs = iter(["1", "1", "2", "3", "1", "4", "1", "5", "1", "0"])
        courier_prompts = []
        courier_output = io.StringIO()

        def fake_courier_input(prompt: str = "") -> str:
            courier_prompts.append(prompt)
            return next(courier_inputs)

        with (
            patch.object(cli.services, "list_couriers", return_value=courier_rows),
            patch.object(
                cli.services,
                "list_ready_deliveries",
                return_value=[ready_delivery],
            ),
            patch.object(
                cli.services,
                "get_courier_deliveries",
                side_effect=[
                    [assigned_delivery],
                    [assigned_delivery],
                    [picked_up_delivery],
                ],
            ),
            patch.object(cli.services, "assign_delivery") as assign_delivery,
            patch.object(cli.services, "update_delivery_status") as update_status,
            patch("builtins.input", side_effect=fake_courier_input),
            contextlib.redirect_stdout(courier_output),
        ):
            cli.courier_menu()

        assign_delivery.assert_called_once_with(89001, 70001)
        self.assertEqual(update_status.call_count, 2)
        update_status.assert_any_call(89001, 70001, "Picked Up")
        update_status.assert_any_call(89001, 70001, "Delivered")
        self.assertIn("Choose a courier number (blank to go back): ", courier_prompts)
        self.assertNotIn("Courier ID", courier_output.getvalue())
        self.assertNotIn("Delivery ID", courier_output.getvalue())
        self.assertNotIn("Order ID", courier_output.getvalue())
        self.assertNotIn("70001", courier_output.getvalue())
        self.assertNotIn("89001", courier_output.getvalue())
        self.assertNotIn("88002", courier_output.getvalue())


if __name__ == "__main__":
    unittest.main()
