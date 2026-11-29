
import sqlite3
import pandas as pd

from src.loader import load_products


def test_sqlite_upsert(tmp_path):
    csv_path = tmp_path / "clean.csv"
    db_path = tmp_path / "test.db"

    product = {
        "sku": "SKU-HEA-0001",
        "name": "Product",
        "brand": "Brand",
        "category": "Health",
        "price": 10.0,
        "original_price": None,
        "rating": 4.5,
        "availability": "in_stock",
        "source_url": "https://example.com",
        "scraped_at": "2026-11-21",
    }

    pd.DataFrame([product]).to_csv(csv_path, index=False)

    # First load
    load_products(csv_path, db_path, min_records=1)

    # Second load: same product
    load_products(csv_path, db_path, min_records=1)

    with sqlite3.connect(db_path) as con:
        count = con.execute(
            "SELECT COUNT(*) FROM products"
        ).fetchone()[0]

        assert count == 1

    # Update product price and rating
    product["price"] = 15.0
    product["rating"] = 4.8

    pd.DataFrame([product]).to_csv(csv_path, index=False)

    # Load updated product
    load_products(csv_path, db_path, min_records=1)

    with sqlite3.connect(db_path) as con:
        rows = con.execute(
            """
            SELECT sku, price, rating, original_price
            FROM products
            """
        ).fetchall()

        assert len(rows) == 1
        assert rows[0][0] == "SKU-HEA-0001"
        assert rows[0][1] == 15.0
        assert rows[0][2] == 4.8
        assert rows[0][3] is None
