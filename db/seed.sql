INSERT INTO stores
    (store_id, name, phone, cuisine_category, min_order, open_time, close_time, plus_code)
VALUES
    ('CHAIN01_PATRA_01', 'Aegean Slice', '+30 2610 100101', 'Italian', 8.00, '10:00', '23:00', 'GJ5J+4H Patras'),
    ('CHAIN02_PATRA_01', 'Olive & Thyme', '+30 2610 100202', 'Greek', 5.00, '11:00', '22:30', 'GJ5J+6Q Patras'),
    ('CHAIN03_PATRA_01', 'Wok This Way', '+30 2610 100303', 'Asian', 10.00, '12:00', '23:30', 'GJ5J+8M Patras');

INSERT INTO customers
    (customer_id, first_name, last_name, email, password, phone, plus_code)
VALUES
    (1, 'Eleni', 'Papadopoulou', 'eleni@example.edu', 'demo123', '+30 690 100 0001', 'GJ5J+2P Patras'),
    (2, 'Nikos', 'Georgiou', 'nikos@example.edu', 'demo123', '+30 690 100 0002', 'GJ5J+3R Patras'),
    (3, 'Maria', 'Dimitriou', 'maria@example.edu', 'demo123', '+30 690 100 0003', 'GJ5J+5T Patras');

INSERT INTO addresses
    (address_id, city, street, number, postal_code, customer_id, store_id)
VALUES
    (1, 'Patras', 'Korinthou', '120', '26221', 1, NULL),
    (2, 'Patras', 'Kanakari', '45', '26222', 2, NULL),
    (3, 'Patras', 'Agiou Andreou', '88', '26221', 3, NULL),
    (4, 'Patras', 'Riga Fereou', '16', '26221', NULL, 'CHAIN01_PATRA_01'),
    (5, 'Patras', 'Maizonos', '33', '26223', NULL, 'CHAIN02_PATRA_01'),
    (6, 'Patras', 'Gounari', '72', '26222', NULL, 'CHAIN03_PATRA_01');

INSERT INTO categories (category_id, name) VALUES
    (1, 'Pizza'),
    (2, 'Pasta'),
    (3, 'Greek Plates'),
    (4, 'Salads'),
    (5, 'Noodles'),
    (6, 'Rice Bowls');

INSERT INTO products
    (product_id, store_id, category_id, name, current_price, discount, description)
VALUES
    (1, 'CHAIN01_PATRA_01', 1, 'Margherita Pizza', 8.50, 0, 'Tomato, mozzarella, fresh basil'),
    (2, 'CHAIN01_PATRA_01', 1, 'Pepperoni Pizza', 10.50, 5, 'Tomato, mozzarella, pepperoni'),
    (3, 'CHAIN01_PATRA_01', 2, 'Pesto Penne', 9.00, 0, 'Penne with basil pesto and parmesan'),
    (4, 'CHAIN01_PATRA_01', 4, 'Caprese Salad', 7.50, 0, 'Tomato, mozzarella, basil and olive oil'),
    (5, 'CHAIN02_PATRA_01', 3, 'Chicken Souvlaki', 9.50, 0, 'Grilled chicken, pita and tzatziki'),
    (6, 'CHAIN02_PATRA_01', 3, 'Spanakopita', 6.50, 0, 'Spinach and feta filo pie'),
    (7, 'CHAIN02_PATRA_01', 4, 'Village Salad', 8.00, 0, 'Tomato, cucumber, olives and feta'),
    (8, 'CHAIN03_PATRA_01', 5, 'Vegetable Pad Thai', 11.00, 0, 'Rice noodles, vegetables and peanuts'),
    (9, 'CHAIN03_PATRA_01', 5, 'Chicken Ramen', 12.50, 0, 'Noodles, chicken, egg and broth'),
    (10, 'CHAIN03_PATRA_01', 6, 'Tofu Rice Bowl', 10.50, 0, 'Rice, tofu and seasonal vegetables');

INSERT INTO extra_ingredients (extra_id, name, current_price) VALUES
    (1, 'Extra mozzarella', 1.00),
    (2, 'Olives', 0.75),
    (3, 'Mushrooms', 0.90),
    (4, 'Feta', 1.20),
    (5, 'Extra chicken', 2.00),
    (6, 'Boiled egg', 1.00);

INSERT INTO product_extras (product_id, extra_id) VALUES
    (1, 1), (1, 2), (1, 3),
    (2, 1), (2, 2), (2, 3),
    (3, 1), (3, 3),
    (4, 1), (4, 2),
    (5, 4), (5, 5),
    (6, 4),
    (7, 2), (7, 4),
    (8, 3), (8, 5),
    (9, 5), (9, 6),
    (10, 3), (10, 4);

INSERT INTO couriers (courier_id, first_name, last_name, phone) VALUES
    (1, 'Petros', 'Ioannou', '+30 690 200 0001'),
    (2, 'Sofia', 'Nikolaou', '+30 690 200 0002');

INSERT INTO orders
    (order_id, customer_id, store_id, order_date, status, service_fee, delivery_address_snapshot, notes)
VALUES
    (1, 1, 'CHAIN01_PATRA_01', '2026-11-28 18:20:00', 'Completed', 0.50, 'Korinthou 120, Patras, 26221', 'No onions'),
    (2, 2, 'CHAIN02_PATRA_01', '2026-11-28 19:05:00', 'Completed', 0.50, 'Kanakari 45, Patras, 26222', ''),
    (3, 3, 'CHAIN03_PATRA_01', '2026-11-29 20:10:00', 'Completed', 0.50, 'Agiou Andreou 88, Patras, 26221', 'Mild spice');

INSERT INTO order_lines (line_id, order_id, product_id, quantity, unit_price_snapshot) VALUES
    (1, 1, 1, 1, 8.50),
    (2, 1, 3, 1, 9.00),
    (3, 2, 5, 2, 9.50),
    (4, 2, 7, 1, 8.00),
    (5, 3, 8, 1, 11.00),
    (6, 3, 10, 1, 10.50);

INSERT INTO order_line_extras (line_id, extra_id, extra_price_snapshot) VALUES
    (1, 1, 1.00),
    (1, 2, 0.75),
    (3, 4, 1.20),
    (5, 3, 0.90),
    (6, 4, 1.20);

INSERT INTO payments (transaction_id, order_id, method, provider, status) VALUES
    (1, 1, 'card', 'DemoPay', 'Paid'),
    (2, 2, 'cash', 'Cash on delivery', 'Paid'),
    (3, 3, 'card', 'DemoPay', 'Paid');

INSERT INTO deliveries
    (delivery_id, order_id, courier_id, delivery_cost, status, assigned_at, picked_up_at, completed_at)
VALUES
    (1, 1, 1, 2.50, 'Delivered', '2026-11-28 18:25:00', '2026-11-28 18:45:00', '2026-11-28 19:05:00'),
    (2, 2, 2, 2.50, 'Delivered', '2026-11-28 19:10:00', '2026-11-28 19:40:00', '2026-11-28 20:05:00'),
    (3, 3, 1, 2.50, 'Delivered', '2026-11-29 20:15:00', '2026-11-29 20:35:00', '2026-11-29 21:00:00');

INSERT INTO reviews (review_id, customer_id, store_id, rating, comment, review_date) VALUES
    (1, 1, 'CHAIN01_PATRA_01', 5, 'Great pizza and quick delivery.', '2026-11-28 19:10:00'),
    (2, 2, 'CHAIN02_PATRA_01', 4, 'Fresh food and friendly service.', '2026-11-28 20:10:00'),
    (3, 3, 'CHAIN03_PATRA_01', 5, 'Excellent noodles.', '2026-11-29 21:05:00');
