
import json
import sqlite3
from pathlib import Path
from uuid import UUID


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATABASE_PATH = PROJECT_ROOT / "data" / "business.db"
CATALOG_PATH = PROJECT_ROOT / "data" / "menu.json"


# Fields required for every product
REQUIRED_FIELDS = {
    "id",
    "name",
    "description",
    "price",
    "image_url",
    "category",
    "available",
    "sold_out",
    "featured",
    "manual_sold_out",
    "ingredient_sold_out",
    "is_orderable",
}


def load_catalog():
    """Load and validate the business catalog from JSON."""

    with CATALOG_PATH.open("r", encoding="utf-8") as file:
        catalog = json.load(file)

    if not isinstance(catalog, dict):
        raise ValueError("The catalog must be a JSON object.")

    business = catalog.get("business")
    products = catalog.get("products")

    if not isinstance(business, dict):
        raise ValueError("Business information is missing.")

    if not isinstance(business.get("name"), str) or not business["name"].strip():
        raise ValueError("Business name is invalid.")

    if not isinstance(business.get("currency"), str) or not business["currency"].strip():
        raise ValueError("Business currency is invalid.")

    if not isinstance(products, list) or not products:
        raise ValueError("The product list is empty or invalid.")

    seen_ids = set()

    for index, product in enumerate(products, start=1):

        if not isinstance(product, dict):
            raise ValueError(f"Product {index} must be an object.")

        missing_fields = REQUIRED_FIELDS - product.keys()

        if missing_fields:
            raise ValueError(
                f"Product {index} is missing: {sorted(missing_fields)}"
            )

        # Validate text fields
        for field in ("id", "name", "description", "image_url", "category"):
            if not isinstance(product[field], str) or not product[field].strip():
                raise ValueError(
                    f"Product {index} has an invalid {field}."
                )

        # Validate UUID
        try:
            UUID(product["id"])
        except ValueError as error:
            raise ValueError(
                f"Product {index} has an invalid UUID."
            ) from error

        # Check for duplicate product IDs
        if product["id"] in seen_ids:
            raise ValueError(
                f"Duplicate product ID: {product['id']}"
            )

        seen_ids.add(product["id"])

        # Validate price
        if type(product["price"]) is not int or product["price"] < 0:
            raise ValueError(
                f"Product {index} has an invalid price."
            )

        # Validate Boolean fields
        boolean_fields = (
            "available",
            "sold_out",
            "featured",
            "manual_sold_out",
            "ingredient_sold_out",
            "is_orderable",
        )

        for field in boolean_fields:
            if type(product[field]) is not bool:
                raise ValueError(
                    f"Product {index}: {field} must be true or false."
                )

    return business, products


def seed_database():
    """Import validated business data into SQLite."""

    business, products = load_catalog()

    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            "Database not found. Run create_database.py first."
        )

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        with connection:

            # Update business information
            connection.execute(
                """
                INSERT INTO business (id, name, currency)
                VALUES (1, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    currency = excluded.currency
                """,
                (business["name"], business["currency"]),
            )

            # Replace existing products with the validated catalog
            connection.execute("DELETE FROM products")

            # Prepare product records
            product_records = []

            for product in products:
                product_records.append((
                    product["id"],
                    product["name"],
                    product["description"],
                    product["price"],
                    product["image_url"],
                    product["category"],
                    int(product["available"]),
                    int(product["sold_out"]),
                    int(product["featured"]),
                    int(product["manual_sold_out"]),
                    int(product["ingredient_sold_out"]),
                    int(product["is_orderable"]),
                ))

            # Insert all products
            connection.executemany(
                """
                INSERT INTO products (
                    id, name, description, price, image_url,
                    category, available, sold_out, featured,
                    manual_sold_out, ingredient_sold_out, is_orderable
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                product_records,
            )

        print(f"Business: {business['name']}")
        print(f"Imported products: {len(products)}")
        print("Database import completed successfully.")

    finally:
        connection.close()


if __name__ == "__main__":
    seed_database()
