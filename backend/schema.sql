-- Orders table schema
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    deliverydate TEXT NOT NULL,  -- ISO 8601 format: YYYY-MM-DD
    status TEXT NOT NULL,
    cost REAL NOT NULL,
    x REAL NOT NULL,  -- dimension x
    y REAL NOT NULL,  -- dimension y
    z REAL NOT NULL,  -- dimension z
    client_name TEXT NOT NULL,
    decedent_first_name TEXT NOT NULL,
    decedent_last_name TEXT NOT NULL,
    production_notes TEXT,
    general_notes TEXT,
    client_uploads TEXT,  -- JSON array of image URLs stored as TEXT
    client_approval INTEGER NOT NULL DEFAULT 0,  -- 0 = false, 1 = true (SQLite boolean)
    taxable INTEGER NOT NULL DEFAULT 1,  -- 0 = false, 1 = true (SQLite boolean)
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Index on common query fields
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS idx_orders_deliverydate ON orders(deliverydate);
CREATE INDEX IF NOT EXISTS idx_orders_client_name ON orders(client_name);

-- Trigger to update updated_at timestamp
CREATE TRIGGER IF NOT EXISTS update_orders_timestamp
AFTER UPDATE ON orders
BEGIN
    UPDATE orders SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;
