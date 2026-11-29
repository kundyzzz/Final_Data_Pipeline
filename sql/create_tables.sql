CREATE TABLE IF NOT EXISTS products (
    sku TEXT PRIMARY KEY NOT NULL,
    name TEXT NOT NULL,
    brand TEXT NOT NULL DEFAULT 'Unknown',
    category TEXT NOT NULL DEFAULT 'Unknown',
    price REAL NOT NULL CHECK(price > 0),
    original_price REAL CHECK(original_price IS NULL OR original_price > 0),
    rating REAL CHECK(rating IS NULL OR (rating >= 0 AND rating <= 5)),
    availability TEXT NOT NULL CHECK(availability IN ('in_stock','out_of_stock','unknown')),
    source_url TEXT,
    scraped_at TEXT,
    loaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
