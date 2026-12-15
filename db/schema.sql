PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS stores (
    store_id VARCHAR(40) PRIMARY KEY,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    cuisine_category TEXT NOT NULL,
    min_order REAL NOT NULL DEFAULT 0 CHECK (min_order >= 0),
    open_time TEXT NOT NULL,
    close_time TEXT NOT NULL,
    plus_code TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    phone TEXT NOT NULL,
    plus_code TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS addresses (
    address_id INTEGER PRIMARY KEY,
    city TEXT NOT NULL,
    street TEXT NOT NULL,
    number TEXT NOT NULL,
    postal_code TEXT NOT NULL,
    customer_id INTEGER UNIQUE REFERENCES customers(customer_id)
        ON DELETE CASCADE ON UPDATE CASCADE, -- Address is owned by and removed with its customer.
    store_id VARCHAR(40) UNIQUE REFERENCES stores(store_id)
        ON DELETE CASCADE ON UPDATE CASCADE, -- Address is owned by and removed with its store.
    CHECK (
        (customer_id IS NOT NULL AND store_id IS NULL)
        OR (customer_id IS NULL AND store_id IS NOT NULL)
    )
);

CREATE TABLE IF NOT EXISTS categories (
    category_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY,
    store_id VARCHAR(40) NOT NULL REFERENCES stores(store_id)
        ON DELETE CASCADE ON UPDATE CASCADE, -- Store cleanup removes its catalog products.
    category_id INTEGER NOT NULL REFERENCES categories(category_id)
        ON DELETE RESTRICT ON UPDATE CASCADE, -- Categories in use cannot be removed.
    name TEXT NOT NULL,
    current_price REAL NOT NULL CHECK (current_price >= 0),
    discount REAL NOT NULL DEFAULT 0 CHECK (discount BETWEEN 0 AND 100),
    description TEXT NOT NULL,
    UNIQUE (store_id, name)
);

CREATE TABLE IF NOT EXISTS extra_ingredients (
    extra_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    current_price REAL NOT NULL CHECK (current_price >= 0)
);

CREATE TABLE IF NOT EXISTS product_extras (
    product_id INTEGER NOT NULL REFERENCES products(product_id)
        ON DELETE CASCADE ON UPDATE CASCADE, -- Product customizations are dependent rows.
    extra_id INTEGER NOT NULL REFERENCES extra_ingredients(extra_id)
        ON DELETE CASCADE ON UPDATE CASCADE, -- Extra links are removed with their ingredient.
    PRIMARY KEY (product_id, extra_id)
);

CREATE TABLE IF NOT EXISTS orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id)
        ON DELETE RESTRICT ON UPDATE CASCADE, -- Preserve customer order history.
    store_id VARCHAR(40) NOT NULL REFERENCES stores(store_id)
        ON DELETE RESTRICT ON UPDATE CASCADE, -- Preserve store order history.
    order_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status TEXT NOT NULL DEFAULT 'Pending'
        CHECK (status IN ('Pending', 'Preparing', 'Ready', 'Completed', 'Cancelled')),
    service_fee REAL NOT NULL DEFAULT 0 CHECK (service_fee >= 0),
    delivery_address_snapshot TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    total_amount REAL NOT NULL DEFAULT 0 CHECK (total_amount >= 0)
);

CREATE TABLE IF NOT EXISTS order_lines (
    line_id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(order_id)
        ON DELETE CASCADE ON UPDATE CASCADE, -- Order lines are owned by an order.
    product_id INTEGER NOT NULL REFERENCES products(product_id)
        ON DELETE RESTRICT ON UPDATE CASCADE, -- Keep products referenced by historical lines.
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price_snapshot REAL NOT NULL CHECK (unit_price_snapshot >= 0)
);

CREATE TABLE IF NOT EXISTS order_line_extras (
    line_id INTEGER NOT NULL REFERENCES order_lines(line_id)
        ON DELETE CASCADE ON UPDATE CASCADE, -- Selected extras are owned by an order line.
    extra_id INTEGER NOT NULL REFERENCES extra_ingredients(extra_id)
        ON DELETE RESTRICT ON UPDATE CASCADE, -- Preserve extras referenced by saved line items.
    extra_price_snapshot REAL NOT NULL CHECK (extra_price_snapshot >= 0),
    PRIMARY KEY (line_id, extra_id)
);

CREATE TABLE IF NOT EXISTS payments (
    transaction_id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL UNIQUE REFERENCES orders(order_id)
        ON DELETE CASCADE ON UPDATE CASCADE, -- Payment is a dependent order record.
    method TEXT NOT NULL CHECK (method IN ('cash', 'card')),
    provider TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('Pending', 'Paid', 'Failed', 'Refunded'))
);

CREATE TABLE IF NOT EXISTS couriers (
    courier_id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    phone TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS deliveries (
    delivery_id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL UNIQUE REFERENCES orders(order_id)
        ON DELETE CASCADE ON UPDATE CASCADE, -- Delivery is a dependent order record.
    courier_id INTEGER REFERENCES couriers(courier_id)
        ON DELETE RESTRICT ON UPDATE CASCADE, -- Retain courier assignment history.
    delivery_cost REAL NOT NULL CHECK (delivery_cost >= 0),
    status TEXT NOT NULL DEFAULT 'Pending'
        CHECK (status IN ('Pending', 'Assigned', 'Picked Up', 'Delivered')),
    assigned_at TEXT,
    picked_up_at TEXT,
    completed_at TEXT,
    CHECK (
        (status = 'Pending' AND courier_id IS NULL AND assigned_at IS NULL)
        OR (status <> 'Pending' AND courier_id IS NOT NULL AND assigned_at IS NOT NULL)
    ),
    CHECK (
        (status IN ('Pending', 'Assigned') AND picked_up_at IS NULL AND completed_at IS NULL)
        OR (status = 'Picked Up' AND picked_up_at IS NOT NULL AND completed_at IS NULL)
        OR (status = 'Delivered' AND picked_up_at IS NOT NULL AND completed_at IS NOT NULL)
    )
);

CREATE TABLE IF NOT EXISTS reviews (
    review_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id)
        ON DELETE RESTRICT ON UPDATE CASCADE, -- Keep authors of historical reviews.
    store_id VARCHAR(40) NOT NULL REFERENCES stores(store_id)
        ON DELETE RESTRICT ON UPDATE CASCADE, -- Keep stores referenced by reviews.
    order_id INTEGER UNIQUE REFERENCES orders(order_id)
        ON DELETE CASCADE ON UPDATE CASCADE, -- A review cannot outlive its linked order.
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT NOT NULL DEFAULT '',
    review_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_orders_customer_date ON orders(customer_id, order_date DESC);
CREATE INDEX IF NOT EXISTS idx_orders_store_status ON orders(store_id, status);
CREATE INDEX IF NOT EXISTS idx_order_lines_order ON order_lines(order_id);
CREATE INDEX IF NOT EXISTS idx_order_line_extras_line ON order_line_extras(line_id);
CREATE INDEX IF NOT EXISTS idx_deliveries_status_courier
    ON deliveries(status, courier_id);
CREATE INDEX IF NOT EXISTS idx_deliveries_courier_assigned
    ON deliveries(courier_id, assigned_at DESC, delivery_id DESC);
CREATE INDEX IF NOT EXISTS idx_reviews_store ON reviews(store_id);

CREATE TRIGGER IF NOT EXISTS reviews_require_delivered_order_before_insert
BEFORE INSERT ON reviews
BEGIN
    SELECT CASE
        WHEN NEW.order_id IS NULL OR NOT EXISTS (
            SELECT 1
            FROM orders AS o
            JOIN deliveries AS d ON d.order_id = o.order_id
            WHERE o.order_id = NEW.order_id
              AND o.customer_id = NEW.customer_id
              AND o.store_id = NEW.store_id
              AND o.status = 'Completed'
              AND d.status = 'Delivered'
        )
        THEN RAISE(ABORT, 'reviews require the customer''s delivered order')
    END;
END;

CREATE TRIGGER IF NOT EXISTS reviews_require_delivered_order_before_update
BEFORE UPDATE OF customer_id, store_id, order_id ON reviews
BEGIN
    SELECT CASE
        WHEN NEW.order_id IS NULL OR NOT EXISTS (
            SELECT 1
            FROM orders AS o
            JOIN deliveries AS d ON d.order_id = o.order_id
            WHERE o.order_id = NEW.order_id
              AND o.customer_id = NEW.customer_id
              AND o.store_id = NEW.store_id
              AND o.status = 'Completed'
              AND d.status = 'Delivered'
        )
        THEN RAISE(ABORT, 'reviews require the customer''s delivered order')
    END;
END;

CREATE TRIGGER IF NOT EXISTS order_lines_total_after_insert
AFTER INSERT ON order_lines
BEGIN
    UPDATE orders
    SET total_amount = service_fee
        + COALESCE((SELECT delivery_cost FROM deliveries WHERE order_id = NEW.order_id), 0)
        + COALESCE((
            SELECT SUM(ol.quantity * ol.unit_price_snapshot)
            FROM order_lines AS ol
            WHERE ol.order_id = NEW.order_id
        ), 0)
        + COALESCE((
            SELECT SUM(ole.extra_price_snapshot)
            FROM order_lines AS ol
            JOIN order_line_extras AS ole ON ole.line_id = ol.line_id
            WHERE ol.order_id = NEW.order_id
        ), 0)
    WHERE order_id = NEW.order_id;
END;

CREATE TRIGGER IF NOT EXISTS order_lines_total_after_update
AFTER UPDATE ON order_lines
BEGIN
    UPDATE orders
    SET total_amount = service_fee
        + COALESCE((SELECT delivery_cost FROM deliveries WHERE order_id = NEW.order_id), 0)
        + COALESCE((
            SELECT SUM(ol.quantity * ol.unit_price_snapshot)
            FROM order_lines AS ol
            WHERE ol.order_id = NEW.order_id
        ), 0)
        + COALESCE((
            SELECT SUM(ole.extra_price_snapshot)
            FROM order_lines AS ol
            JOIN order_line_extras AS ole ON ole.line_id = ol.line_id
            WHERE ol.order_id = NEW.order_id
        ), 0)
    WHERE order_id = NEW.order_id;
END;

CREATE TRIGGER IF NOT EXISTS order_lines_total_after_delete
AFTER DELETE ON order_lines
BEGIN
    UPDATE orders
    SET total_amount = service_fee
        + COALESCE((SELECT delivery_cost FROM deliveries WHERE order_id = OLD.order_id), 0)
        + COALESCE((
            SELECT SUM(ol.quantity * ol.unit_price_snapshot)
            FROM order_lines AS ol
            WHERE ol.order_id = OLD.order_id
        ), 0)
        + COALESCE((
            SELECT SUM(ole.extra_price_snapshot)
            FROM order_lines AS ol
            JOIN order_line_extras AS ole ON ole.line_id = ol.line_id
            WHERE ol.order_id = OLD.order_id
        ), 0)
    WHERE order_id = OLD.order_id;
END;

CREATE TRIGGER IF NOT EXISTS order_line_extras_total_after_insert
AFTER INSERT ON order_line_extras
BEGIN
    UPDATE orders
    SET total_amount = service_fee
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
    WHERE order_id = (SELECT order_id FROM order_lines WHERE line_id = NEW.line_id);
END;

CREATE TRIGGER IF NOT EXISTS order_line_extras_total_after_update
AFTER UPDATE ON order_line_extras
BEGIN
    UPDATE orders
    SET total_amount = service_fee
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
    WHERE order_id = (SELECT order_id FROM order_lines WHERE line_id = NEW.line_id);
END;

CREATE TRIGGER IF NOT EXISTS order_line_extras_total_after_delete
AFTER DELETE ON order_line_extras
BEGIN
    UPDATE orders
    SET total_amount = service_fee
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
    WHERE order_id = (
        SELECT order_id FROM order_lines WHERE line_id = OLD.line_id
    );
END;

CREATE TRIGGER IF NOT EXISTS deliveries_total_after_insert
AFTER INSERT ON deliveries
BEGIN
    UPDATE orders
    SET total_amount = service_fee
        + NEW.delivery_cost
        + COALESCE((
            SELECT SUM(ol.quantity * ol.unit_price_snapshot)
            FROM order_lines AS ol
            WHERE ol.order_id = NEW.order_id
        ), 0)
        + COALESCE((
            SELECT SUM(ole.extra_price_snapshot)
            FROM order_lines AS ol
            JOIN order_line_extras AS ole ON ole.line_id = ol.line_id
            WHERE ol.order_id = NEW.order_id
        ), 0)
    WHERE order_id = NEW.order_id;
END;

CREATE TRIGGER IF NOT EXISTS deliveries_total_after_update
AFTER UPDATE OF delivery_cost ON deliveries
BEGIN
    UPDATE orders
    SET total_amount = service_fee
        + NEW.delivery_cost
        + COALESCE((
            SELECT SUM(ol.quantity * ol.unit_price_snapshot)
            FROM order_lines AS ol
            WHERE ol.order_id = NEW.order_id
        ), 0)
        + COALESCE((
            SELECT SUM(ole.extra_price_snapshot)
            FROM order_lines AS ol
            JOIN order_line_extras AS ole ON ole.line_id = ol.line_id
            WHERE ol.order_id = NEW.order_id
        ), 0)
    WHERE order_id = NEW.order_id;
END;

CREATE TRIGGER IF NOT EXISTS orders_total_after_service_fee_update
AFTER UPDATE OF service_fee ON orders
BEGIN
    UPDATE orders
    SET total_amount = NEW.service_fee
        + COALESCE((SELECT delivery_cost FROM deliveries WHERE order_id = NEW.order_id), 0)
        + COALESCE((
            SELECT SUM(ol.quantity * ol.unit_price_snapshot)
            FROM order_lines AS ol
            WHERE ol.order_id = NEW.order_id
        ), 0)
        + COALESCE((
            SELECT SUM(ole.extra_price_snapshot)
            FROM order_lines AS ol
            JOIN order_line_extras AS ole ON ole.line_id = ol.line_id
            WHERE ol.order_id = NEW.order_id
        ), 0)
    WHERE order_id = NEW.order_id;
END;
