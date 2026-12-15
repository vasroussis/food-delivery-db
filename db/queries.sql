-- Representative read queries for the food-delivery schema.
-- These statements use IDs from db/seed.sql and can be run on a seeded database.

-- Browse stores by cuisine, with case-insensitive filtering and stable ordering.
SELECT store_id, name, cuisine_category, min_order, open_time, close_time
FROM stores
WHERE cuisine_category LIKE '%Greek%' COLLATE NOCASE
ORDER BY name;

-- Read a store menu with categories and optional extras in one query.
SELECT p.product_id, p.name, c.name AS category, p.current_price,
       p.discount, p.description, e.extra_id, e.name AS extra_name,
       e.current_price AS extra_current_price
FROM products AS p
JOIN categories AS c ON c.category_id = p.category_id
LEFT JOIN product_extras AS pe ON pe.product_id = p.product_id
LEFT JOIN extra_ingredients AS e ON e.extra_id = pe.extra_id
WHERE p.store_id = 'CHAIN01_PATRA_01'
ORDER BY c.name, p.name, e.name;

-- Customer order history with pagination (the first page of 20).
SELECT o.order_id, s.name AS store_name, o.order_date, o.status,
       o.total_amount, o.delivery_address_snapshot
FROM orders AS o
JOIN stores AS s ON s.store_id = o.store_id
WHERE o.customer_id = 1
ORDER BY o.order_date DESC, o.order_id DESC
LIMIT 20 OFFSET 0;

-- Store order queue filtered by active preparation statuses.
SELECT o.order_id, o.order_date, o.status, o.notes, o.total_amount,
       c.first_name || ' ' || c.last_name AS customer_name
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
WHERE o.store_id = 'CHAIN01_PATRA_01'
  AND o.status IN ('Pending', 'Preparing', 'Ready')
ORDER BY o.order_date, o.order_id
LIMIT 20 OFFSET 0;

-- Details for one order, including selected extras.
SELECT p.name AS product_name, ol.quantity, ol.unit_price_snapshot,
       COALESCE(GROUP_CONCAT(e.name, ', '), '') AS extras
FROM order_lines AS ol
JOIN products AS p ON p.product_id = ol.product_id
LEFT JOIN order_line_extras AS ole ON ole.line_id = ol.line_id
LEFT JOIN extra_ingredients AS e ON e.extra_id = ole.extra_id
WHERE ol.order_id = 1
GROUP BY ol.line_id
ORDER BY ol.line_id;

-- Ready unassigned deliveries and a courier's assigned/in-progress/completed jobs.
-- Each branch is independently limited; UNION ALL retains both result groups.
WITH ready_deliveries AS (
    SELECT d.delivery_id, d.order_id, d.status, s.name AS store_name,
           o.delivery_address_snapshot
    FROM deliveries AS d
    JOIN orders AS o ON o.order_id = d.order_id
    JOIN stores AS s ON s.store_id = o.store_id
    WHERE o.status = 'Ready'
      AND d.status = 'Pending'
      AND d.courier_id IS NULL
    ORDER BY d.delivery_id
    LIMIT 10
),
assigned_deliveries AS (
    SELECT d.delivery_id, d.order_id, d.status, s.name AS store_name,
           o.delivery_address_snapshot
    FROM deliveries AS d
    JOIN orders AS o ON o.order_id = d.order_id
    JOIN stores AS s ON s.store_id = o.store_id
    WHERE d.courier_id = 1
      AND d.status IN ('Assigned', 'Picked Up', 'Delivered')
    ORDER BY d.assigned_at DESC, d.delivery_id DESC
    LIMIT 20
)
SELECT 'Ready' AS delivery_group, delivery_id, order_id, status,
       store_name, delivery_address_snapshot
FROM ready_deliveries
UNION ALL
SELECT 'Assigned' AS delivery_group, delivery_id, order_id, status,
       store_name, delivery_address_snapshot
FROM assigned_deliveries;

-- Store ratings and gross delivered revenue, aggregated separately to avoid
-- multiplying reviews by orders in the joined result.
WITH delivered_orders AS (
    SELECT o.store_id,
           COUNT(*) AS order_count,
           SUM(o.total_amount) AS delivered_order_value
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
       COALESCE(o.order_count, 0) AS delivered_order_count,
       COALESCE(o.delivered_order_value, 0) AS delivered_order_value
FROM stores AS s
LEFT JOIN ratings AS r ON r.store_id = s.store_id
LEFT JOIN delivered_orders AS o ON o.store_id = s.store_id
ORDER BY
    CASE WHEN r.average_rating IS NULL THEN 1 ELSE 0 END,
    r.average_rating DESC,
    delivered_order_value DESC;

-- Most-ordered products and extras, using aggregation and UNION ALL.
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
ORDER BY times_ordered DESC, item_type, item_name;

-- Average pickup-to-delivery time for each courier.
SELECT c.courier_id, c.first_name || ' ' || c.last_name AS courier_name,
       ROUND(AVG(
           (julianday(d.completed_at) - julianday(d.picked_up_at)) * 24 * 60
       ), 1) AS average_delivery_minutes,
       COUNT(d.delivery_id) AS completed_deliveries
FROM couriers AS c
LEFT JOIN deliveries AS d
  ON d.courier_id = c.courier_id AND d.status = 'Delivered'
GROUP BY c.courier_id
ORDER BY average_delivery_minutes;
