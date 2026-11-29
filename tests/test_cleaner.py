
import pandas as pd
from src.cleaner import clean_dataframe


def test_cleaning_duplicates_and_invalid_rows():
    raw = pd.DataFrame([
        {
            "sku": "sku-hea-0001",
            "name": "  Nice  Product ",
            "price": "$10.50",
            "rating": "4.5",
            "availability": "In Stock",
        },
        {
            "sku": "SKU-HEA-0001",
            "name": " Nice Product ",
            "price": "$12",
            "rating": "4.2",
            "availability": "In Stock",
        },
        {
            "sku": "SKU-HEA-0002",
            "name": "Bad",
            "price": "-1",
            "rating": "6",
        },
    ])

    cleaned = clean_dataframe(raw)

    assert len(cleaned) == 1
    assert cleaned.iloc[0]["sku"] == "SKU-HEA-0001"
    assert cleaned.iloc[0]["price"] == 12
    assert cleaned.iloc[0]["availability"] == "in_stock"
    assert cleaned.iloc[0]["name"] == "Nice Product"
    assert cleaned.iloc[0]["rating"] == 4.2
