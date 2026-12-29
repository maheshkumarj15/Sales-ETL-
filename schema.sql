DROP TABLE IF EXISTS order_audit;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;

CREATE TABLE products (
    product_id   INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    category     TEXT NOT NULL,
    price        REAL NOT NULL
);

CREATE TABLE orders (
    order_id    INTEGER PRIMARY KEY,
    order_date  TEXT NOT NULL,
    customer_id INTEGER NOT NULL,
    product_id  INTEGER NOT NULL REFERENCES products(product_id),
    region      TEXT NOT NULL,
    quantity    INTEGER NOT NULL CHECK (quantity > 0),
    amount      REAL NOT NULL
);

CREATE TABLE order_audit (
    audit_id     INTEGER PRIMARY KEY,
    order_id     INTEGER,
    old_quantity INTEGER,
    new_quantity INTEGER,
    changed_at   TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Runs by itself whenever an order quantity changes
CREATE TRIGGER log_quantity_change
AFTER UPDATE OF quantity ON orders
BEGIN
    INSERT INTO order_audit (order_id, old_quantity, new_quantity)
    VALUES (OLD.order_id, OLD.quantity, NEW.quantity);
END;
