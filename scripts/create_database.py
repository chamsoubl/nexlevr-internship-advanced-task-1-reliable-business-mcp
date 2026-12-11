
import sqlite3
from pathlib import Path


# Find the root directory of our project
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Define the database location
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "business.db"


def create_database():
    # Create the data directory if needed
    DATA_DIR.mkdir(exist_ok=True)

    # Connect to SQLite
    connection = sqlite3.connect(DATABASE_PATH)

    try:
        # Create business information table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS business (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                name TEXT NOT NULL,
                currency TEXT NOT NULL
            )
        """)

        # Create products table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                price INTEGER NOT NULL CHECK (price >= 0),
                image_url TEXT NOT NULL,
                category TEXT NOT NULL,
                available INTEGER NOT NULL CHECK (available IN (0, 1)),
                sold_out INTEGER NOT NULL CHECK (sold_out IN (0, 1)),
                featured INTEGER NOT NULL CHECK (featured IN (0, 1)),
                manual_sold_out INTEGER NOT NULL CHECK (manual_sold_out IN (0, 1)),
                ingredient_sold_out INTEGER NOT NULL CHECK (ingredient_sold_out IN (0, 1)),
                is_orderable INTEGER NOT NULL CHECK (is_orderable IN (0, 1))
            )
        """)

        # Insert business information
        connection.execute("""
            INSERT OR IGNORE INTO business (id, name, currency)
            VALUES (1, 'HYFUX MIXBAR', 'DZD')
        """)

        connection.commit()

    finally:
        connection.close()

    print("Database structure created successfully.")


if __name__ == "__main__":
    create_database()
