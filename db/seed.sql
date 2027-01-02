INSERT INTO stores
    (store_id, name, phone, cuisine_category, min_order, open_time, close_time, plus_code)
VALUES
    ('CHAIN01_PATRA_01', 'Aegean Slice', '+30 2610 100101', 'Italian', 8.00, '10:00', '23:00', 'GJ5J+4H Patras'),
    ('CHAIN02_PATRA_01', 'Olive & Thyme', '+30 2610 100202', 'Greek', 5.00, '11:00', '22:30', 'GJ5J+6Q Patras'),
    ('CHAIN03_PATRA_01', 'Wok This Way', '+30 2610 100303', 'Asian', 10.00, '12:00', '23:30', 'GJ5J+8M Patras'),
    ('CHAIN01_PATRA_02', 'Aegean Slice Central', '+30 2610 100104', 'Italian', 9.00, '10:30', '23:30', 'GJ5J+8K Patras'),
    ('CHAIN04_PATRA_01', 'Burger Harbor', '+30 2610 100405', 'Burgers', 7.50, '11:00', '02:00', 'GJ5J+7M Patras'),
    ('CHAIN05_PATRA_01', 'Acropolis Coffee', '+30 2610 100506', 'Coffee & Bakery', 4.00, '07:00', '21:00', 'GJ5J+3P Patras'),
    ('CHAIN06_PATRA_01', 'Green Route', '+30 2610 100607', 'Healthy/Salads', 6.50, '09:00', '22:00', 'GJ5J+5R Patras'),
    ('CHAIN02_PATRA_02', 'Mythos Taverna', '+30 2610 100208', 'Greek', 8.50, '12:00', '23:30', 'GJ5J+9T Patras'),
    ('CHAIN03_PATRA_02', 'Sakura Express', '+30 2610 100309', 'Asian', 9.50, '11:30', '23:00', 'GJ5J+2W Patras'),
    ('CHAIN04_PATRA_02', 'Patra Burger Lab', '+30 2610 100410', 'Burgers', 8.00, '12:00', '01:30', 'GJ5J+4X Patras'),
    ('CHAIN05_PATRA_02', 'Kafeneio 26', '+30 2610 100511', 'Coffee & Bakery', 3.50, '06:30', '20:30', 'GJ5J+6Y Patras'),
    ('CHAIN06_PATRA_02', 'Bowl District', '+30 2610 100612', 'Healthy/Salads', 7.00, '10:00', '22:30', 'GJ5J+8Z Patras'),
    ('CHAIN01_PATRA_03', 'Neapoli Pizza', '+30 2610 100113', 'Italian', 7.50, '11:30', '23:00', 'GJ5J+1B Patras'),
    ('CHAIN07_PATRA_01', 'Seaside Mezze', '+30 2610 100714', 'Greek', 12.00, '13:00', '00:30', 'GJ5J+3D Patras');

INSERT INTO customers
    (customer_id, first_name, last_name, username, email, password, phone, plus_code)
VALUES
    (1, 'Eleni', 'Papadopoulou', 'customer_1', 'eleni@example.edu', 'demo123', '+30 690 100 0001', 'GJ5J+2P Patras'),
    (2, 'Nikos', 'Georgiou', 'customer_2', 'nikos@example.edu', 'demo123', '+30 690 100 0002', 'GJ5J+3R Patras'),
    (3, 'Maria', 'Dimitriou', 'customer_3', 'maria@example.edu', 'demo123', '+30 690 100 0003', 'GJ5J+5T Patras'),
    (4, 'Giorgos', 'Papadakis', 'giorgos_p', 'giorgos.p@example.gr', 'demo123', '+30 690 100 0004', 'GJ5J+7V Patras'),
    (5, 'Katerina', 'Nikolaou', 'katerina_n', 'katerina.n@example.gr', 'demo123', '+30 690 100 0005', 'GJ5J+9X Patras'),
    (6, 'Ioanna', 'Kostopoulou', 'ioanna_k', 'ioanna.k@example.gr', 'demo123', '+30 690 100 0006', 'GJ5J+1Z Patras'),
    (7, 'Dimitris', 'Karalis', 'dimitris_k', 'dimitris.k@example.gr', 'demo123', '+30 690 100 0007', 'GJ5J+2A Patras'),
    (8, 'Anna', 'Vasilaki', 'anna_v', 'anna.v@example.gr', 'demo123', '+30 690 100 0008', 'GJ5J+4C Patras'),
    (9, 'Panagiotis', 'Lamprou', 'panagiotis_l', 'panagiotis.l@example.gr', 'demo123', '+30 690 100 0009', 'GJ5J+6E Patras'),
    (10, 'Sofia', 'Ralli', 'sofia_r', 'sofia.r@example.gr', 'demo123', '+30 690 100 0010', 'GJ5J+8G Patras'),
    (11, 'Christos', 'Mavridis', 'christos_m', 'christos.m@example.gr', 'demo123', '+30 690 100 0011', 'GJ5J+1I Patras'),
    (12, 'Eleni', 'Tsikouri', 'eleni_t', 'eleni.t@example.gr', 'demo123', '+30 690 100 0012', 'GJ5J+3K Patras'),
    (13, 'Alexandros', 'Petrou', 'alex_p', 'alex.petrou@example.gr', 'demo123', '+30 690 100 0013', 'GJ5J+5M Patras'),
    (14, 'Vasiliki', 'Zervou', 'vasiliki_z', 'vasiliki.z@example.gr', 'demo123', '+30 690 100 0014', 'GJ5J+7O Patras'),
    (15, 'Konstantinos', 'Anagnou', 'kostas_a', 'kostas.a@example.gr', 'demo123', '+30 690 100 0015', 'GJ5J+9Q Patras'),
    (16, 'Melina', 'Stamou', 'melina_s', 'melina.s@example.gr', 'demo123', '+30 690 100 0016', 'GJ5J+2S Patras'),
    (17, 'Theodoros', 'Maniatis', 'theodoros_m', 'theodoros.m@example.gr', 'demo123', '+30 690 100 0017', 'GJ5J+4U Patras'),
    (18, 'Chara', 'Liapi', 'chara_l', 'chara.l@example.gr', 'demo123', '+30 690 100 0018', 'GJ5J+6W Patras'),
    (19, 'Michalis', 'Delis', 'michalis_d', 'michalis.d@example.gr', 'demo123', '+30 690 100 0019', 'GJ5J+8Y Patras'),
    (20, 'Despina', 'Kyriou', 'despina_k', 'despina.k@example.gr', 'demo123', '+30 690 100 0020', 'GJ5J+1C Patras');

INSERT INTO addresses
    (address_id, city, street, number, postal_code, customer_id, store_id)
VALUES
    (1, 'Patras', 'Korinthou', '120', '26221', 1, NULL),
    (2, 'Patras', 'Kanakari', '45', '26222', 2, NULL),
    (3, 'Patras', 'Agiou Andreou', '88', '26221', 3, NULL),
    (4, 'Patras', 'Riga Fereou', '16', '26221', NULL, 'CHAIN01_PATRA_01'),
    (5, 'Patras', 'Maizonos', '33', '26223', NULL, 'CHAIN02_PATRA_01'),
    (6, 'Patras', 'Gounari', '72', '26222', NULL, 'CHAIN03_PATRA_01'),
    (7, 'Patras', 'Maizonos', '61', '26223', 4, NULL),
    (8, 'Patras', 'Ermou', '22', '26221', 5, NULL),
    (9, 'Patras', 'Agios Nikolaou', '14', '26221', 6, NULL),
    (10, 'Patras', 'Trion Navarchon', '75', '26222', 7, NULL),
    (11, 'Rio', 'Patreos', '18', '26504', 8, NULL),
    (12, 'Patras', 'Zaimi', '105', '26221', 9, NULL),
    (13, 'Patras', 'Karaiskaki', '28', '26223', 10, NULL),
    (14, 'Patras', 'Korinthou', '202', '26221', 11, NULL),
    (15, 'Patras', 'Germanou', '9', '26221', 12, NULL),
    (16, 'Patras', 'Pantokratoros', '33', '26222', 13, NULL),
    (17, 'Rio', 'G. Papandreou', '42', '26504', 14, NULL),
    (18, 'Patras', 'Riga Fereou', '54', '26221', 15, NULL),
    (19, 'Patras', 'Aratou', '17', '26221', 16, NULL),
    (20, 'Patras', 'Pavlou Mela', '36', '26223', 17, NULL),
    (21, 'Vrahneika', 'Othonos', '12', '25002', 18, NULL),
    (22, 'Patras', 'Dim. Gounari', '71', '26222', 19, NULL),
    (23, 'Patras', 'Kolokotroni', '49', '26221', 20, NULL),
    (27, 'Patras', 'Aratou', '8', '26221', NULL, 'CHAIN01_PATRA_02'),
    (28, 'Patras', 'Gerokostopoulou', '31', '26221', NULL, 'CHAIN04_PATRA_01'),
    (29, 'Patras', 'Maizonos', '66', '26223', NULL, 'CHAIN05_PATRA_01'),
    (30, 'Patras', 'Riga Fereou', '96', '26221', NULL, 'CHAIN06_PATRA_01'),
    (31, 'Patras', 'Kanakari', '74', '26222', NULL, 'CHAIN02_PATRA_02'),
    (32, 'Patras', 'Gounari', '130', '26222', NULL, 'CHAIN03_PATRA_02'),
    (33, 'Patras', 'Korinthou', '240', '26221', NULL, 'CHAIN04_PATRA_02'),
    (34, 'Patras', 'Germanou', '44', '26221', NULL, 'CHAIN05_PATRA_02'),
    (35, 'Rio', 'Aristotelous', '25', '26504', NULL, 'CHAIN06_PATRA_02'),
    (36, 'Patras', 'Neapoleos', '19', '26223', NULL, 'CHAIN01_PATRA_03'),
    (37, 'Rio', 'Aktis Dymaion', '58', '26504', NULL, 'CHAIN07_PATRA_01');

INSERT INTO categories (category_id, name) VALUES
    (1, 'Pizza'),
    (2, 'Pasta'),
    (3, 'Greek Plates'),
    (4, 'Salads'),
    (5, 'Noodles'),
    (6, 'Rice Bowls'),
    (7, 'Burgers'),
    (8, 'Coffee & Bakery'),
    (9, 'Healthy Bowls'),
    (10, 'Seafood');

INSERT INTO extra_ingredients (extra_id, name, current_price) VALUES
    (1, 'Extra mozzarella', 1.00),
    (2, 'Olives', 0.75),
    (3, 'Mushrooms', 0.90),
    (4, 'Feta', 1.20),
    (5, 'Extra chicken', 2.00),
    (6, 'Boiled egg', 1.00),
    (7, 'Bacon', 1.80),
    (8, 'Cheddar', 1.30),
    (9, 'Avocado', 1.50),
    (10, 'Jalapenos', 0.80),
    (11, 'Roasted peppers', 0.90),
    (12, 'Pesto', 1.10),
    (13, 'Honey mustard', 0.70),
    (14, 'Garlic sauce', 0.60),
    (15, 'Coleslaw', 0.80),
    (16, 'Tofu', 1.40),
    (17, 'Hummus', 1.20),
    (18, 'Oat milk', 0.50);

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

INSERT INTO products
    (product_id, store_id, category_id, name, current_price, discount, description)
VALUES
    (11, 'CHAIN01_PATRA_02', 1, 'Four Cheese Pizza', 12.50, 15, 'Mozzarella, feta, cheddar and parmesan'),
    (12, 'CHAIN01_PATRA_02', 1, 'Mediterranean Pizza', 11.50, 10, 'Tomato, olives, peppers and feta'),
    (13, 'CHAIN01_PATRA_02', 2, 'Beef Ragout Penne', 13.00, 0, 'Penne, slow-cooked beef and tomato'),
    (14, 'CHAIN01_PATRA_02', 4, 'Arugula Burrata', 10.50, 20, 'Arugula, burrata and cherry tomato'),
    (15, 'CHAIN01_PATRA_02', 10, 'Grilled Octopus', 16.50, 10, 'Char-grilled octopus with lemon'),
    (16, 'CHAIN01_PATRA_02', 1, 'Spicy Diavola', 12.00, 0, 'Tomato, mozzarella and hot salami'),
    (17, 'CHAIN01_PATRA_02', 8, 'Tiramisu', 5.50, 0, 'Classic mascarpone and espresso dessert'),
    (18, 'CHAIN04_PATRA_01', 7, 'Harbor Cheeseburger', 9.50, 10, 'Beef patty, cheddar and house sauce'),
    (19, 'CHAIN04_PATRA_01', 7, 'Smoky Bacon Burger', 10.50, 15, 'Beef, bacon, onion and barbecue sauce'),
    (20, 'CHAIN04_PATRA_01', 7, 'Plant Burger', 9.00, 0, 'Plant patty, avocado and garlic sauce'),
    (21, 'CHAIN04_PATRA_01', 4, 'Crispy Chicken Salad', 8.50, 0, 'Chicken, lettuce and honey mustard'),
    (22, 'CHAIN04_PATRA_01', 7, 'Double Harbor Burger', 13.50, 0, 'Two patties, cheddar and caramelized onion'),
    (23, 'CHAIN04_PATRA_01', 8, 'Chocolate Brownie', 4.50, 0, 'Warm brownie with cocoa ganache'),
    (24, 'CHAIN04_PATRA_01', 6, 'Loaded Fries', 6.50, 10, 'Fries, cheddar and smoked bacon'),
    (25, 'CHAIN05_PATRA_01', 8, 'Greek Freddo Espresso', 3.80, 0, 'Strong espresso over ice'),
    (26, 'CHAIN05_PATRA_01', 8, 'Cappuccino Freddo', 4.20, 0, 'Cold cappuccino with soft foam'),
    (27, 'CHAIN05_PATRA_01', 8, 'Bougatza Slice', 3.50, 15, 'Crisp filo pastry with vanilla cream'),
    (28, 'CHAIN05_PATRA_01', 8, 'Chocolate Croissant', 3.20, 0, 'Buttery croissant with chocolate'),
    (29, 'CHAIN05_PATRA_01', 8, 'Carrot Cake', 4.80, 10, 'Spiced carrot cake with cream cheese'),
    (30, 'CHAIN05_PATRA_01', 8, 'Fresh Orange Juice', 4.00, 0, 'Pressed oranges with no added sugar'),
    (31, 'CHAIN05_PATRA_01', 8, 'Iced Vanilla Latte', 4.60, 0, 'Espresso, milk and vanilla'),
    (32, 'CHAIN06_PATRA_01', 9, 'Quinoa Power Bowl', 10.50, 15, 'Quinoa, avocado, chickpea and greens'),
    (33, 'CHAIN06_PATRA_01', 9, 'Green Protein Bowl', 11.00, 10, 'Chicken, broccoli and brown rice'),
    (34, 'CHAIN06_PATRA_01', 4, 'Supergreen Salad', 9.50, 0, 'Kale, cucumber, avocado and seeds'),
    (35, 'CHAIN06_PATRA_01', 9, 'Mediterranean Hummus Bowl', 9.00, 0, 'Hummus, vegetables and quinoa'),
    (36, 'CHAIN06_PATRA_01', 6, 'Miso Salmon Bowl', 14.50, 20, 'Salmon, rice, greens and miso'),
    (37, 'CHAIN06_PATRA_01', 8, 'Protein Smoothie', 6.00, 0, 'Banana, berries and oat milk'),
    (38, 'CHAIN06_PATRA_01', 4, 'Rainbow Detox Salad', 8.80, 10, 'Beetroot, carrot, cabbage and seeds'),
    (39, 'CHAIN02_PATRA_02', 3, 'Lamb Kleftiko', 15.50, 10, 'Slow-baked lamb, herbs and potatoes'),
    (40, 'CHAIN02_PATRA_02', 3, 'Moussaka', 12.50, 0, 'Layered eggplant, potato and beef'),
    (41, 'CHAIN02_PATRA_02', 3, 'Stuffed Peppers', 11.00, 15, 'Rice, herbs and tomato sauce'),
    (42, 'CHAIN02_PATRA_02', 3, 'Grilled Sea Bass', 17.00, 10, 'Sea bass with lemon and oregano'),
    (43, 'CHAIN02_PATRA_02', 4, 'Greek Village Salad', 8.50, 0, 'Tomato, cucumber, feta and olives'),
    (44, 'CHAIN02_PATRA_02', 8, 'Galaktoboureko', 5.50, 0, 'Semolina custard filo dessert'),
    (45, 'CHAIN02_PATRA_02', 10, 'Fried Calamari', 12.50, 0, 'Crispy calamari with lemon');

INSERT INTO products
    (product_id, store_id, category_id, name, current_price, discount, description)
VALUES
    (46, 'CHAIN03_PATRA_02', 5, 'Chicken Yaki Soba', 12.00, 10, 'Wok noodles, chicken and vegetables'),
    (47, 'CHAIN03_PATRA_02', 5, 'Vegetable Gyoza', 8.50, 15, 'Pan-fried vegetable dumplings'),
    (48, 'CHAIN03_PATRA_02', 6, 'Teriyaki Salmon Bowl', 15.50, 10, 'Glazed salmon, rice and greens'),
    (49, 'CHAIN03_PATRA_02', 5, 'Spicy Tuna Ramen', 13.50, 0, 'Spicy broth, tuna and noodles'),
    (50, 'CHAIN03_PATRA_02', 6, 'Tofu Katsu Bowl', 11.50, 0, 'Crispy tofu, rice and curry sauce'),
    (51, 'CHAIN03_PATRA_02', 8, 'Matcha Cheesecake', 5.80, 0, 'Matcha cheesecake with biscuit base'),
    (52, 'CHAIN03_PATRA_02', 10, 'Crispy Shrimp', 14.00, 10, 'Shrimp, chili mayo and lime'),
    (53, 'CHAIN04_PATRA_02', 7, 'Patra BBQ Burger', 11.50, 10, 'Beef, barbecue sauce and onions'),
    (54, 'CHAIN04_PATRA_02', 7, 'Chicken Deluxe', 10.00, 15, 'Crispy chicken, slaw and garlic sauce'),
    (55, 'CHAIN04_PATRA_02', 7, 'Blue Cheese Burger', 12.50, 0, 'Beef, blue cheese and arugula'),
    (56, 'CHAIN04_PATRA_02', 7, 'Falafel Burger', 9.50, 10, 'Falafel, hummus and roasted peppers'),
    (57, 'CHAIN04_PATRA_02', 6, 'Crispy Chicken Fries', 7.50, 0, 'Fries topped with crispy chicken'),
    (58, 'CHAIN04_PATRA_02', 4, 'Caesar Burger Salad', 8.50, 0, 'Lettuce, chicken and Caesar dressing'),
    (59, 'CHAIN04_PATRA_02', 8, 'Peanut Butter Shake', 5.50, 0, 'Milkshake with peanut butter'),
    (60, 'CHAIN05_PATRA_02', 8, 'Greek Coffee', 2.50, 0, 'Traditional briki coffee'),
    (61, 'CHAIN05_PATRA_02', 8, 'Almond Croissant', 3.80, 10, 'Flaky croissant with almond cream'),
    (62, 'CHAIN05_PATRA_02', 8, 'Pistachio Bun', 4.20, 15, 'Soft bun with pistachio filling'),
    (63, 'CHAIN05_PATRA_02', 8, 'Cold Brew', 4.10, 0, 'Slow-steeped coffee over ice'),
    (64, 'CHAIN05_PATRA_02', 8, 'Spinach Pie', 3.60, 0, 'Traditional spinach and feta pie'),
    (65, 'CHAIN05_PATRA_02', 8, 'Lemon Cake', 4.00, 10, 'Moist lemon sponge'),
    (66, 'CHAIN05_PATRA_02', 8, 'Hot Chocolate', 4.50, 0, 'Dark chocolate drink with milk'),
    (67, 'CHAIN06_PATRA_02', 9, 'Vegan Buddha Bowl', 11.50, 15, 'Tofu, grains, avocado and greens'),
    (68, 'CHAIN06_PATRA_02', 9, 'Chicken Poke Bowl', 13.00, 10, 'Chicken, rice, edamame and cucumber'),
    (69, 'CHAIN06_PATRA_02', 4, 'Harvest Salad', 10.00, 0, 'Roasted pumpkin, grains and feta'),
    (70, 'CHAIN06_PATRA_02', 9, 'Protein Pesto Bowl', 12.50, 10, 'Chicken, pasta, pesto and vegetables'),
    (71, 'CHAIN06_PATRA_02', 6, 'Coconut Lentil Bowl', 10.50, 0, 'Red lentils, coconut and brown rice'),
    (72, 'CHAIN06_PATRA_02', 8, 'Berry Oat Smoothie', 6.50, 0, 'Berries, banana and oat milk'),
    (73, 'CHAIN06_PATRA_02', 4, 'Seaweed Citrus Salad', 9.50, 15, 'Seaweed, orange and sesame'),
    (74, 'CHAIN01_PATRA_03', 1, 'Neapolitan Marinara', 9.50, 10, 'Tomato, garlic and oregano'),
    (75, 'CHAIN01_PATRA_03', 1, 'Prosciutto Pizza', 13.50, 15, 'Prosciutto, mozzarella and arugula'),
    (76, 'CHAIN01_PATRA_03', 2, 'Seafood Linguine', 15.50, 10, 'Shrimp, mussels and tomato'),
    (77, 'CHAIN01_PATRA_03', 2, 'Truffle Mushroom Pasta', 14.00, 0, 'Mushroom cream and truffle aroma'),
    (78, 'CHAIN01_PATRA_03', 4, 'Panzanella', 8.50, 0, 'Tomato, bread and basil'),
    (79, 'CHAIN01_PATRA_03', 8, 'Cannoli', 4.80, 0, 'Crisp pastry with ricotta cream'),
    (80, 'CHAIN01_PATRA_03', 10, 'Garlic Prawns', 16.00, 10, 'Prawns with garlic and herbs');

INSERT INTO products
    (product_id, store_id, category_id, name, current_price, discount, description)
VALUES
    (81, 'CHAIN07_PATRA_01', 3, 'Seafood Mezze Plate', 18.50, 10, 'Shrimp, calamari and grilled fish'),
    (82, 'CHAIN07_PATRA_01', 3, 'Chef Mezze Selection', 16.00, 15, 'Hummus, tzatziki, feta and dolmadakia'),
    (83, 'CHAIN07_PATRA_01', 10, 'Grilled Prawns', 17.50, 10, 'Prawns with lemon and oregano'),
    (84, 'CHAIN07_PATRA_01', 10, 'Mussels Saganaki', 14.50, 0, 'Mussels, tomato and feta'),
    (85, 'CHAIN07_PATRA_01', 4, 'Citrus Sea Salad', 11.50, 10, 'Greens, citrus and herbs'),
    (86, 'CHAIN07_PATRA_01', 3, 'Dolmadakia', 9.50, 0, 'Vine leaves stuffed with rice and herbs'),
    (87, 'CHAIN07_PATRA_01', 8, 'Greek Yogurt Honey', 5.50, 0, 'Yogurt, honey and walnuts');

INSERT INTO product_extras (product_id, extra_id) VALUES
    (1,1),(1,2),(1,3),(2,1),(2,2),(2,3),(3,1),(3,3),(4,1),(4,2),
    (5,4),(5,5),(6,4),(7,2),(7,4),(8,3),(8,5),(9,5),(9,6),(10,3),(10,4),
    (11,1),(11,4),(11,8),(12,2),(12,4),(12,11),(13,5),(13,12),(14,1),(14,9),
    (15,11),(15,14),(16,1),(16,10),(17,18),(18,8),(18,14),(19,7),(19,13),(20,9),(20,14),
    (21,5),(21,13),(22,8),(22,7),(23,18),(24,7),(24,8),(25,18),(26,18),(27,18),
    (28,18),(29,18),(30,18),(31,18),(32,9),(32,16),(33,5),(33,9),(34,9),(34,17),
    (35,17),(35,11),(36,9),(36,16),(37,18),(38,9),(38,17),(39,4),(39,11),(40,4),
    (41,4),(41,11),(42,11),(42,14),(43,4),(43,2),(44,18),(45,2),(45,14),
    (46,5),(46,11),(47,16),(47,17),(48,9),(48,16),(49,5),(49,10),(50,16),(50,12),
    (51,18),(52,10),(52,14),(53,8),(53,11),(54,14),(54,15),(55,8),(55,11),
    (56,9),(56,17),(57,8),(57,15),(58,5),(58,13),(59,18),(60,18),(61,18),
    (62,18),(63,18),(64,4),(64,2),(65,18),(66,18),(67,9),(67,16),(67,17),
    (68,5),(68,9),(69,4),(69,11),(70,5),(70,12),(71,16),(71,17),(72,18),(73,9),(73,11),
    (74,1),(74,2),(75,1),(75,9),(76,5),(76,2),(77,3),(77,12),(78,1),(78,2),
    (79,18),(80,2),(80,14),(81,4),(81,5),(82,4),(82,17),(83,14),(83,11),
    (84,4),(84,11),(85,9),(85,17),(86,4),(86,17),(87,18);

INSERT INTO couriers (courier_id, first_name, last_name, phone) VALUES
    (1, 'Petros', 'Ioannou', '+30 690 200 0001'),
    (2, 'Sofia', 'Nikolaou', '+30 690 200 0002'),
    (3, 'Nikos', 'Vasilas', '+30 690 200 0003'),
    (4, 'Elena', 'Matsouka', '+30 690 200 0004'),
    (5, 'Giannis', 'Raptis', '+30 690 200 0005'),
    (6, 'Maria', 'Sideri', '+30 690 200 0006'),
    (7, 'Kostas', 'Drivas', '+30 690 200 0007'),
    (8, 'Ilektra', 'Pappa', '+30 690 200 0008');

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

INSERT INTO orders
    (order_id, customer_id, store_id, order_date, status, service_fee, delivery_address_snapshot, notes)
VALUES
    (4,4,'CHAIN02_PATRA_01','2026-11-30 12:30:00','Completed',0.50,'Maizonos 61, Patras, 26223',''),
    (5,5,'CHAIN03_PATRA_01','2026-12-01 13:10:00','Completed',0.50,'Ermou 22, Patras, 26221','No chili'),
    (6,6,'CHAIN04_PATRA_01','2026-12-01 18:40:00','Completed',0.50,'Agios Nikolaou 14, Patras, 26221',''),
    (7,7,'CHAIN05_PATRA_01','2026-12-02 09:15:00','Completed',0.50,'Trion Navarchon 75, Patras, 26222','Decaf please'),
    (8,8,'CHAIN06_PATRA_01','2026-12-02 13:25:00','Completed',0.50,'Patreos 18, Rio, 26504','Extra avocado'),
    (9,9,'CHAIN01_PATRA_02','2026-12-03 20:05:00','Completed',0.50,'Zaimi 105, Patras, 26221',''),
    (10,10,'CHAIN02_PATRA_02','2026-12-03 21:10:00','Completed',0.50,'Karaiskaki 28, Patras, 26223',''),
    (11,11,'CHAIN03_PATRA_02','2026-12-04 19:30:00','Completed',0.50,'Korinthou 202, Patras, 26221','Mild'),
    (12,12,'CHAIN04_PATRA_02','2026-12-04 20:15:00','Completed',0.50,'Germanou 9, Patras, 26221',''),
    (13,13,'CHAIN05_PATRA_02','2026-12-05 08:20:00','Completed',0.50,'Pantokratoros 33, Patras, 26222','Oat milk'),
    (14,14,'CHAIN06_PATRA_02','2026-12-05 14:05:00','Completed',0.50,'G. Papandreou 42, Rio, 26504',''),
    (15,15,'CHAIN01_PATRA_03','2026-12-06 19:45:00','Completed',0.50,'Riga Fereou 54, Patras, 26221','Well done'),
    (16,16,'CHAIN07_PATRA_01','2026-12-06 20:30:00','Completed',0.50,'Aratou 17, Patras, 26221',''),
    (17,17,'CHAIN02_PATRA_01','2026-12-07 13:00:00','Completed',0.50,'Pavlou Mela 36, Patras, 26223','No salad'),
    (18,18,'CHAIN03_PATRA_01','2026-12-07 18:55:00','Completed',0.50,'Othonos 12, Vrahneika, 25002',''),
    (19,19,'CHAIN04_PATRA_01','2026-12-08 12:20:00','Completed',0.50,'Dim. Gounari 71, Patras, 26222','Extra sauce'),
    (20,20,'CHAIN05_PATRA_01','2026-12-08 17:30:00','Completed',0.50,'Kolokotroni 49, Patras, 26221',''),
    (21,4,'CHAIN06_PATRA_01','2026-12-09 13:40:00','Completed',0.50,'Maizonos 61, Patras, 26223',''),
    (22,5,'CHAIN01_PATRA_02','2026-12-09 20:10:00','Completed',0.50,'Ermou 22, Patras, 26221',''),
    (23,6,'CHAIN02_PATRA_02','2026-12-10 14:15:00','Completed',0.50,'Agios Nikolaou 14, Patras, 26221',''),
    (24,7,'CHAIN03_PATRA_02','2026-12-10 19:25:00','Completed',0.50,'Trion Navarchon 75, Patras, 26222',''),
    (25,8,'CHAIN04_PATRA_02','2026-12-11 18:35:00','Completed',0.50,'Agiou Andreou 63, Patras, 26221','No onions'),
    (26,9,'CHAIN05_PATRA_02','2026-12-11 09:10:00','Completed',0.50,'Zaimi 105, Patras, 26221',''),
    (27,10,'CHAIN06_PATRA_02','2026-12-12 12:45:00','Completed',0.50,'Karaiskaki 28, Patras, 26223',''),
    (28,11,'CHAIN01_PATRA_03','2026-12-12 20:05:00','Completed',0.50,'Korinthou 202, Patras, 26221',''),
    (29,12,'CHAIN07_PATRA_01','2026-12-13 13:20:00','Completed',0.50,'Germanou 9, Patras, 26221',''),
    (30,13,'CHAIN02_PATRA_01','2026-12-13 18:25:00','Completed',0.50,'Pantokratoros 33, Patras, 26222',''),
    (31,14,'CHAIN03_PATRA_01','2026-12-14 19:10:00','Completed',0.50,'G. Papandreou 42, Rio, 26504',''),
    (32,15,'CHAIN04_PATRA_01','2026-12-14 20:35:00','Completed',0.50,'Riga Fereou 54, Patras, 26221',''),
    (33,16,'CHAIN05_PATRA_01','2026-12-14 10:15:00','Completed',0.50,'Aratou 17, Patras, 26221',''),
    (34,17,'CHAIN06_PATRA_01','2026-12-14 14:30:00','Completed',0.50,'Pavlou Mela 36, Patras, 26223',''),
    (35,18,'CHAIN01_PATRA_02','2026-12-14 21:05:00','Completed',0.50,'Othonos 12, Vrahneika, 25002',''),
    (36,19,'CHAIN02_PATRA_02','2026-12-15 13:15:00','Completed',0.50,'Dim. Gounari 71, Patras, 26222',''),
    (37,20,'CHAIN03_PATRA_02','2026-12-15 18:45:00','Completed',0.50,'Kolokotroni 49, Patras, 26221',''),
    (38,4,'CHAIN04_PATRA_02','2026-12-15 12:20:00','Completed',0.50,'Korinthou 155, Patras, 26221',''),
    (39,5,'CHAIN05_PATRA_02','2026-12-15 08:50:00','Completed',0.50,'Ermou 22, Patras, 26221',''),
    (40,6,'CHAIN06_PATRA_02','2026-12-15 13:55:00','Completed',0.50,'Agios Nikolaou 14, Patras, 26221',''),
    (41,7,'CHAIN01_PATRA_03','2026-12-15 19:20:00','Completed',0.50,'Trion Navarchon 75, Patras, 26222',''),
    (42,8,'CHAIN07_PATRA_01','2026-12-15 20:10:00','Completed',0.50,'Agiou Andreou 63, Patras, 26221',''),
    (43,9,'CHAIN02_PATRA_01','2026-12-14 12:10:00','Completed',0.50,'Zaimi 105, Patras, 26221',''),
    (44,10,'CHAIN03_PATRA_01','2026-12-13 20:00:00','Completed',0.50,'Karaiskaki 28, Patras, 26223',''),
    (45,11,'CHAIN04_PATRA_01','2026-12-12 19:15:00','Completed',0.50,'Korinthou 202, Patras, 26221',''),
    (46,12,'CHAIN05_PATRA_01','2026-12-11 10:30:00','Completed',0.50,'Germanou 9, Patras, 26221',''),
    (47,13,'CHAIN06_PATRA_01','2026-12-10 15:05:00','Completed',0.50,'Pantokratoros 33, Patras, 26222',''),
    (48,14,'CHAIN01_PATRA_02','2026-12-09 21:10:00','Completed',0.50,'G. Papandreou 42, Rio, 26504',''),
    (49,15,'CHAIN02_PATRA_02','2026-12-08 14:40:00','Completed',0.50,'Riga Fereou 54, Patras, 26221',''),
    (50,16,'CHAIN03_PATRA_02','2026-12-07 20:20:00','Completed',0.50,'Aratou 17, Patras, 26221',''),
    (51,17,'CHAIN04_PATRA_02','2026-12-06 18:50:00','Completed',0.50,'Pavlou Mela 36, Patras, 26223',''),
    (52,18,'CHAIN05_PATRA_02','2026-12-05 09:30:00','Completed',0.50,'Othonos 12, Vrahneika, 25002',''),
    (53,19,'CHAIN06_PATRA_02','2026-12-04 13:35:00','Completed',0.50,'Dim. Gounari 71, Patras, 26222',''),
    (54,20,'CHAIN01_PATRA_03','2026-12-03 19:05:00','Completed',0.50,'Kolokotroni 49, Patras, 26221',''),
    (55,4,'CHAIN07_PATRA_01','2026-12-02 21:15:00','Completed',0.50,'Korinthou 155, Patras, 26221',''),
    (56,5,'CHAIN02_PATRA_01','2026-12-01 13:45:00','Completed',0.50,'Ermou 22, Patras, 26221',''),
    (57,6,'CHAIN03_PATRA_01','2026-12-01 18:30:00','Completed',0.50,'Agios Nikolaou 14, Patras, 26221',''),
    (58,7,'CHAIN04_PATRA_01','2026-11-30 20:05:00','Completed',0.50,'Trion Navarchon 75, Patras, 26222',''),
    (59,8,'CHAIN05_PATRA_01','2026-11-29 10:10:00','Completed',0.50,'Agiou Andreou 63, Patras, 26221',''),
    (60,9,'CHAIN06_PATRA_01','2026-11-28 14:25:00','Completed',0.50,'Zaimi 105, Patras, 26221',''),
    (61,10,'CHAIN01_PATRA_02','2026-11-27 21:20:00','Completed',0.50,'Karaiskaki 28, Patras, 26223',''),
    (62,11,'CHAIN02_PATRA_02','2026-11-26 14:50:00','Completed',0.50,'Korinthou 202, Patras, 26221',''),
    (63,12,'CHAIN03_PATRA_02','2026-11-25 19:35:00','Completed',0.50,'Germanou 9, Patras, 26221',''),
    (64,13,'CHAIN04_PATRA_02','2026-12-15 16:05:00','Pending',0.50,'Pantokratoros 33, Patras, 26222',''),
    (65,14,'CHAIN05_PATRA_02','2026-12-15 16:10:00','Pending',0.50,'G. Papandreou 42, Rio, 26504',''),
    (66,15,'CHAIN06_PATRA_02','2026-12-15 16:15:00','Pending',0.50,'Riga Fereou 54, Patras, 26221','No dressing'),
    (67,16,'CHAIN07_PATRA_01','2026-12-15 16:20:00','Pending',0.50,'Aratou 17, Patras, 26221',''),
    (68,17,'CHAIN01_PATRA_03','2026-12-15 16:25:00','Preparing',0.50,'Pavlou Mela 36, Patras, 26223',''),
    (69,18,'CHAIN02_PATRA_01','2026-12-15 16:28:00','Preparing',0.50,'Othonos 12, Vrahneika, 25002',''),
    (70,19,'CHAIN03_PATRA_01','2026-12-15 16:30:00','Preparing',0.50,'Dim. Gounari 71, Patras, 26222',''),
    (71,20,'CHAIN04_PATRA_01','2026-12-15 16:32:00','Preparing',0.50,'Kolokotroni 49, Patras, 26221','Extra sauce'),
    (72,4,'CHAIN05_PATRA_01','2026-12-15 16:35:00','Preparing',0.50,'Korinthou 155, Patras, 26221',''),
    (73,5,'CHAIN06_PATRA_01','2026-12-15 16:38:00','Ready',0.50,'Ermou 22, Patras, 26221',''),
    (74,6,'CHAIN01_PATRA_02','2026-12-15 16:40:00','Ready',0.50,'Agios Nikolaou 14, Patras, 26221',''),
    (75,7,'CHAIN02_PATRA_02','2026-12-15 16:42:00','Ready',0.50,'Trion Navarchon 75, Patras, 26222',''),
    (76,8,'CHAIN03_PATRA_02','2026-12-15 16:43:00','Ready',0.50,'Agiou Andreou 63, Patras, 26221',''),
    (77,9,'CHAIN04_PATRA_02','2026-12-15 16:44:00','Ready',0.50,'Zaimi 105, Patras, 26221',''),
    (78,10,'CHAIN05_PATRA_02','2026-12-15 16:45:00','Ready',0.50,'Karaiskaki 28, Patras, 26223',''),
    (79,11,'CHAIN06_PATRA_02','2026-12-15 16:46:00','Preparing',0.50,'Korinthou 202, Patras, 26221',''),
    (80,12,'CHAIN07_PATRA_01','2026-12-15 16:48:00','Ready',0.50,'Germanou 9, Patras, 26221','');

INSERT INTO order_lines
    (line_id, order_id, product_id, quantity, unit_price_snapshot)
SELECT
    7 + (o.order_id - 4) * 3,
    o.order_id,
    (SELECT p.product_id FROM products AS p WHERE p.store_id = o.store_id ORDER BY p.product_id LIMIT 1 OFFSET 0),
    1 + ((o.order_id - 4) % 2),
    ROUND((
        SELECT p.current_price * (100 - p.discount) / 100
        FROM products AS p
        WHERE p.store_id = o.store_id
        ORDER BY p.product_id
        LIMIT 1 OFFSET 0
    ), 2)
FROM orders AS o
WHERE o.order_id BETWEEN 4 AND 63;

INSERT INTO order_lines
    (line_id, order_id, product_id, quantity, unit_price_snapshot)
SELECT
    8 + (o.order_id - 4) * 3,
    o.order_id,
    (SELECT p.product_id FROM products AS p WHERE p.store_id = o.store_id ORDER BY p.product_id LIMIT 1 OFFSET 1),
    1 + ((o.order_id - 3) % 3),
    ROUND((
        SELECT p.current_price * (100 - p.discount) / 100
        FROM products AS p
        WHERE p.store_id = o.store_id
        ORDER BY p.product_id
        LIMIT 1 OFFSET 1
    ), 2)
FROM orders AS o
WHERE o.order_id BETWEEN 4 AND 63;

INSERT INTO order_lines
    (line_id, order_id, product_id, quantity, unit_price_snapshot)
SELECT
    9 + (o.order_id - 4) * 3,
    o.order_id,
    (SELECT p.product_id FROM products AS p WHERE p.store_id = o.store_id ORDER BY p.product_id LIMIT 1 OFFSET 2),
    1 + ((o.order_id - 2) % 2),
    ROUND((
        SELECT p.current_price * (100 - p.discount) / 100
        FROM products AS p
        WHERE p.store_id = o.store_id
        ORDER BY p.product_id
        LIMIT 1 OFFSET 2
    ), 2)
FROM orders AS o
WHERE o.order_id BETWEEN 4 AND 63;

INSERT INTO order_lines
    (line_id, order_id, product_id, quantity, unit_price_snapshot)
SELECT
    187 + (o.order_id - 64) * 2,
    o.order_id,
    (SELECT p.product_id FROM products AS p WHERE p.store_id = o.store_id ORDER BY p.product_id LIMIT 1 OFFSET 0),
    1 + ((o.order_id - 64) % 2),
    ROUND((
        SELECT p.current_price * (100 - p.discount) / 100
        FROM products AS p
        WHERE p.store_id = o.store_id
        ORDER BY p.product_id
        LIMIT 1 OFFSET 0
    ), 2)
FROM orders AS o
WHERE o.order_id BETWEEN 64 AND 80;

INSERT INTO order_lines
    (line_id, order_id, product_id, quantity, unit_price_snapshot)
SELECT
    188 + (o.order_id - 64) * 2,
    o.order_id,
    (SELECT p.product_id FROM products AS p WHERE p.store_id = o.store_id ORDER BY p.product_id LIMIT 1 OFFSET 1),
    1,
    ROUND((
        SELECT p.current_price * (100 - p.discount) / 100
        FROM products AS p
        WHERE p.store_id = o.store_id
        ORDER BY p.product_id
        LIMIT 1 OFFSET 1
    ), 2)
FROM orders AS o
WHERE o.order_id BETWEEN 64 AND 80;

INSERT INTO order_line_extras
    (line_id, extra_id, extra_price_snapshot)
SELECT
    ol.line_id,
    pe.extra_id,
    ROUND(e.current_price * ol.quantity, 2)
FROM order_lines AS ol
JOIN product_extras AS pe
  ON pe.product_id = ol.product_id
 AND NOT EXISTS (
    SELECT 1
    FROM product_extras AS pe2
    WHERE pe2.product_id = pe.product_id
      AND pe2.extra_id < pe.extra_id
 )
JOIN extra_ingredients AS e ON e.extra_id = pe.extra_id
WHERE ol.line_id >= 7 AND ol.line_id % 2 = 0;

INSERT INTO payments
    (transaction_id, order_id, method, provider, status)
SELECT
    o.order_id,
    o.order_id,
    CASE WHEN o.order_id % 3 = 0 THEN 'cash' ELSE 'card' END,
    CASE WHEN o.order_id % 3 = 0 THEN 'Cash on delivery' ELSE 'DemoPay' END,
    CASE WHEN o.status = 'Completed' THEN 'Paid' ELSE 'Pending' END
FROM orders AS o
WHERE o.order_id >= 4;

INSERT INTO deliveries
    (delivery_id, order_id, courier_id, delivery_cost, status, assigned_at, picked_up_at, completed_at)
SELECT
    o.order_id,
    o.order_id,
    ((o.order_id - 4) % 8) + 1,
    CASE WHEN o.order_id % 5 = 0 THEN 3.50 ELSE 2.50 END,
    'Delivered',
    o.order_date,
    datetime(o.order_date, '+20 minutes'),
    datetime(o.order_date, '+40 minutes')
FROM orders AS o
WHERE o.status = 'Completed' AND o.order_id >= 4;

INSERT INTO deliveries
    (delivery_id, order_id, courier_id, delivery_cost, status, assigned_at, picked_up_at, completed_at)
VALUES
    (64,64,NULL,2.50,'Pending',NULL,NULL,NULL),
    (65,65,NULL,2.50,'Pending',NULL,NULL,NULL),
    (66,66,NULL,3.50,'Pending',NULL,NULL,NULL),
    (67,67,NULL,2.50,'Pending',NULL,NULL,NULL),
    (68,68,NULL,2.50,'Pending',NULL,NULL,NULL),
    (69,69,NULL,2.50,'Pending',NULL,NULL,NULL),
    (70,70,NULL,3.50,'Pending',NULL,NULL,NULL),
    (71,71,NULL,2.50,'Pending',NULL,NULL,NULL),
    (72,72,NULL,2.50,'Pending',NULL,NULL,NULL),
    (73,73,NULL,2.50,'Pending',NULL,NULL,NULL),
    (74,74,NULL,2.50,'Pending',NULL,NULL,NULL),
    (75,75,NULL,3.50,'Pending',NULL,NULL,NULL),
    (76,76,3,2.50,'Assigned','2026-12-15 16:43:00',NULL,NULL),
    (77,77,5,3.50,'Assigned','2026-12-15 16:44:00',NULL,NULL),
    (78,78,7,2.50,'Assigned','2026-12-15 16:45:00',NULL,NULL),
    (79,79,2,2.50,'Picked Up','2026-12-15 16:46:00','2026-12-15 16:52:00',NULL),
    (80,80,NULL,2.50,'Pending',NULL,NULL,NULL);

INSERT INTO reviews
    (review_id, customer_id, store_id, order_id, rating, comment, review_date)
VALUES
    (1,(SELECT customer_id FROM orders WHERE order_id=4),(SELECT store_id FROM orders WHERE order_id=4),4,5,'Excellent souvlaki and very quick delivery.','2026-12-02 12:00:00'),
    (2,(SELECT customer_id FROM orders WHERE order_id=5),(SELECT store_id FROM orders WHERE order_id=5),5,4,'Fresh noodles and a generous portion.','2026-12-03 13:00:00'),
    (3,(SELECT customer_id FROM orders WHERE order_id=6),(SELECT store_id FROM orders WHERE order_id=6),6,5,'The burger arrived hot and tasted great.','2026-12-03 19:00:00'),
    (4,(SELECT customer_id FROM orders WHERE order_id=7),(SELECT store_id FROM orders WHERE order_id=7),7,3,'Good coffee, but delivery was slightly slow.','2026-12-04 10:00:00'),
    (5,(SELECT customer_id FROM orders WHERE order_id=8),(SELECT store_id FROM orders WHERE order_id=8),8,5,'Healthy bowl was fresh and beautifully packed.','2026-12-04 14:30:00'),
    (6,(SELECT customer_id FROM orders WHERE order_id=9),(SELECT store_id FROM orders WHERE order_id=9),9,4,'Very tasty pizza and crisp crust.','2026-12-05 20:30:00'),
    (7,(SELECT customer_id FROM orders WHERE order_id=10),(SELECT store_id FROM orders WHERE order_id=10),10,5,'The lamb was tender and full of flavor.','2026-12-05 22:00:00'),
    (8,(SELECT customer_id FROM orders WHERE order_id=11),(SELECT store_id FROM orders WHERE order_id=11),11,4,'Good ramen and warm on arrival.','2026-12-06 20:00:00'),
    (9,(SELECT customer_id FROM orders WHERE order_id=12),(SELECT store_id FROM orders WHERE order_id=12),12,2,'Burger was okay but missing the extra sauce.','2026-12-06 21:00:00'),
    (10,(SELECT customer_id FROM orders WHERE order_id=13),(SELECT store_id FROM orders WHERE order_id=13),13,5,'Perfect cold brew and almond croissant.','2026-12-07 09:00:00'),
    (11,(SELECT customer_id FROM orders WHERE order_id=14),(SELECT store_id FROM orders WHERE order_id=14),14,4,'The Buddha bowl was filling and fresh.','2026-12-07 15:00:00'),
    (12,(SELECT customer_id FROM orders WHERE order_id=15),(SELECT store_id FROM orders WHERE order_id=15),15,3,'Pizza was good, though arrived lukewarm.','2026-12-08 20:30:00'),
    (13,(SELECT customer_id FROM orders WHERE order_id=16),(SELECT store_id FROM orders WHERE order_id=16),16,5,'Excellent mezze selection for sharing.','2026-12-08 21:15:00'),
    (14,(SELECT customer_id FROM orders WHERE order_id=17),(SELECT store_id FROM orders WHERE order_id=17),17,4,'Reliable Greek food and easy ordering.','2026-12-09 14:00:00'),
    (15,(SELECT customer_id FROM orders WHERE order_id=18),(SELECT store_id FROM orders WHERE order_id=18),18,3,'Pad Thai was tasty, but the spice level was low.','2026-12-09 19:30:00'),
    (16,(SELECT customer_id FROM orders WHERE order_id=19),(SELECT store_id FROM orders WHERE order_id=19),19,5,'The double burger was worth the wait.','2026-12-10 13:00:00'),
    (17,(SELECT customer_id FROM orders WHERE order_id=20),(SELECT store_id FROM orders WHERE order_id=20),20,4,'Great pastry and espresso at a fair price.','2026-12-10 18:00:00'),
    (18,(SELECT customer_id FROM orders WHERE order_id=21),(SELECT store_id FROM orders WHERE order_id=21),21,5,'Smoothie and bowl arrived fresh and cold.','2026-12-11 14:30:00'),
    (19,(SELECT customer_id FROM orders WHERE order_id=22),(SELECT store_id FROM orders WHERE order_id=22),22,4,'Nice thin crust and balanced ingredients.','2026-12-11 20:50:00'),
    (20,(SELECT customer_id FROM orders WHERE order_id=23),(SELECT store_id FROM orders WHERE order_id=23),23,5,'Moussaka tasted homemade and comforting.','2026-12-12 15:00:00'),
    (21,(SELECT customer_id FROM orders WHERE order_id=24),(SELECT store_id FROM orders WHERE order_id=24),24,3,'Good noodles, but the portions could be larger.','2026-12-12 20:00:00'),
    (22,(SELECT customer_id FROM orders WHERE order_id=25),(SELECT store_id FROM orders WHERE order_id=25),25,5,'The crispy chicken burger was excellent.','2026-12-13 19:15:00'),
    (23,(SELECT customer_id FROM orders WHERE order_id=26),(SELECT store_id FROM orders WHERE order_id=26),26,4,'Coffee was excellent and the pistachio bun was fresh.','2026-12-13 10:00:00'),
    (24,(SELECT customer_id FROM orders WHERE order_id=27),(SELECT store_id FROM orders WHERE order_id=27),27,5,'Colorful bowl, tasty sauce and on-time delivery.','2026-12-14 13:30:00'),
    (25,(SELECT customer_id FROM orders WHERE order_id=28),(SELECT store_id FROM orders WHERE order_id=28),28,4,'Pasta was rich and the prawns were tender.','2026-12-14 21:00:00'),
    (26,(SELECT customer_id FROM orders WHERE order_id=29),(SELECT store_id FROM orders WHERE order_id=29),29,5,'Fantastic seafood mezze, very fresh.','2026-12-15 14:00:00'),
    (27,(SELECT customer_id FROM orders WHERE order_id=30),(SELECT store_id FROM orders WHERE order_id=30),30,2,'Spanakopita was cold and delivery took too long.','2026-12-15 19:10:00'),
    (28,(SELECT customer_id FROM orders WHERE order_id=31),(SELECT store_id FROM orders WHERE order_id=31),31,4,'Chicken ramen had good flavor and arrived safely.','2026-12-15 20:00:00'),
    (29,(SELECT customer_id FROM orders WHERE order_id=32),(SELECT store_id FROM orders WHERE order_id=32),32,5,'Excellent burger and crispy fries.','2026-12-15 21:10:00'),
    (30,(SELECT customer_id FROM orders WHERE order_id=33),(SELECT store_id FROM orders WHERE order_id=33),33,3,'Coffee was good but the bakery item was small.','2026-12-15 11:00:00'),
    (31,(SELECT customer_id FROM orders WHERE order_id=34),(SELECT store_id FROM orders WHERE order_id=34),34,5,'One of the freshest healthy meals in Patras.','2026-12-15 15:20:00'),
    (32,(SELECT customer_id FROM orders WHERE order_id=35),(SELECT store_id FROM orders WHERE order_id=35),35,4,'Four-cheese pizza was rich and nicely baked.','2026-12-15 22:00:00'),
    (33,(SELECT customer_id FROM orders WHERE order_id=36),(SELECT store_id FROM orders WHERE order_id=36),36,5,'Sea bass was perfectly cooked.','2026-12-15 14:30:00'),
    (34,(SELECT customer_id FROM orders WHERE order_id=37),(SELECT store_id FROM orders WHERE order_id=37),37,4,'Soba noodles were satisfying and quick.','2026-12-15 19:30:00'),
    (35,(SELECT customer_id FROM orders WHERE order_id=38),(SELECT store_id FROM orders WHERE order_id=38),38,3,'Burger was tasty, but the shake melted.','2026-12-15 13:00:00'),
    (36,(SELECT customer_id FROM orders WHERE order_id=39),(SELECT store_id FROM orders WHERE order_id=39),39,5,'Greek coffee and lemon cake were perfect.','2026-12-15 10:00:00'),
    (37,(SELECT customer_id FROM orders WHERE order_id=40),(SELECT store_id FROM orders WHERE order_id=40),40,4,'Vegan bowl was varied and very filling.','2026-12-15 14:40:00'),
    (38,(SELECT customer_id FROM orders WHERE order_id=41),(SELECT store_id FROM orders WHERE order_id=41),41,5,'The Neapolitan pizza was excellent.','2026-12-15 20:10:00'),
    (39,(SELECT customer_id FROM orders WHERE order_id=42),(SELECT store_id FROM orders WHERE order_id=42),42,4,'Grilled prawns were fresh and well seasoned.','2026-12-15 21:00:00'),
    (40,(SELECT customer_id FROM orders WHERE order_id=43),(SELECT store_id FROM orders WHERE order_id=43),43,2,'Souvlaki was dry and colder than expected.','2026-12-15 13:00:00');
