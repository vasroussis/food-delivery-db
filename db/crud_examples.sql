-- Safe, repeatable CRUD examples for Phase B(b).
-- Reserved demo IDs: 900001. This script uses the seeded store/category/extra.
-- It removes only rows with these demo IDs, then cleans them up at the end.
-- The final state of the seeded database is unchanged.

BEGIN;

-- Clean up leftovers if a previous run was interrupted.
DELETE FROM orders WHERE order_id = 900001;
DELETE FROM products WHERE product_id = 900001;
DELETE FROM customers WHERE customer_id = 900001;

-- CREATE: add a clearly marked demo customer and product.
INSERT INTO customers
    (customer_id, first_name, last_name, username, email, password, phone, plus_code)
VALUES
    (900001, 'CRUD', 'Demo', 'crud_demo_customer', 'crud-demo@example.invalid',
     'demo-only-not-a-real-password', '+30 000 000 0000', '');

INSERT INTO products
    (product_id, store_id, category_id, name, current_price, discount, description)
VALUES
    (900001, 'CHAIN01_PATRA_01', 1, 'CRUD Demo Product', 4.00, 0,
     'Temporary row used by db/crud_examples.sql');

INSERT INTO product_extras (product_id, extra_id)
VALUES (900001, 1);

-- CREATE: add an order and its dependent records. The total is calculated by
-- the schema triggers as the line, extra, service-fee, and delivery rows arrive.
INSERT INTO orders
    (order_id, customer_id, store_id, status, service_fee, delivery_address_snapshot, notes)
VALUES
    (900001, 900001, 'CHAIN01_PATRA_01', 'Pending', 0.50,
     'CRUD demo address, Patras', 'Temporary CRUD example');

INSERT INTO payments (transaction_id, order_id, method, provider, status)
VALUES (900001, 900001, 'cash', 'Demo', 'Pending');

INSERT INTO deliveries (delivery_id, order_id, delivery_cost, status)
VALUES (900001, 900001, 2.50, 'Pending');

INSERT INTO order_lines (line_id, order_id, product_id, quantity, unit_price_snapshot)
VALUES (900001, 900001, 900001, 1, 4.00);

INSERT INTO order_line_extras (line_id, extra_id, extra_price_snapshot)
VALUES (900001, 1, 0.75);

-- READ: inspect the inserted customer, menu item, and trigger-calculated total.
SELECT customer_id, username, email
FROM customers
WHERE customer_id = 900001;

SELECT product_id, name, current_price, discount
FROM products
WHERE product_id = 900001;

SELECT order_id, status, total_amount
FROM orders
WHERE order_id = 900001;

-- UPDATE: changing a saved line quantity fires the total-recalculation trigger.
UPDATE order_lines
SET quantity = 2
WHERE line_id = 900001;

SELECT order_id, total_amount
FROM orders
WHERE order_id = 900001;

-- ON DELETE RESTRICT: this query identifies the product row that the following
-- DELETE would reject while its order line exists. The intentionally failing
-- DELETE is documented, not executed, so this whole example remains runnable:
-- DELETE FROM products WHERE product_id = 900001;
SELECT product_id, name AS product_protected_by_order_history
FROM products
WHERE product_id = 900001
  AND EXISTS (
      SELECT 1 FROM order_lines WHERE product_id = 900001
  );

-- DELETE: removing the demo order cascades through order_lines,
-- order_line_extras, payments, and deliveries. Removing its product then
-- cascades through product_extras.
DELETE FROM orders WHERE order_id = 900001;
DELETE FROM products WHERE product_id = 900001;
DELETE FROM customers WHERE customer_id = 900001;

COMMIT;
