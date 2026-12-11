
import sqlite3
from pathlib import Path



# Find the root directory of the project
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Define the database location
DATABASE_PATH = PROJECT_ROOT / "data" / "business.db"


def get_connection() -> sqlite3.Connection:
    """
    Open a read-only connection to the business database.
    """

    # Make sure the database exists
    if not DATABASE_PATH.is_file():
        raise FileNotFoundError(
            f"Database not found: {DATABASE_PATH}"
        )

    # Create a SQLite URI with read-only mode
    database_uri = DATABASE_PATH.resolve().as_uri() + "?mode=ro"

    # Open the database without allowing file modifications
    connection = sqlite3.connect(
        database_uri,
        uri=True
    )

    # Allow rows to be accessed using column names
    connection.row_factory = sqlite3.Row

    # Add an additional read-only protection
    connection.execute("PRAGMA query_only = ON")

    return connection

def get_business() -> dict | None:
    """
    Retrieve the business information.
    """

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT name, currency
            FROM business
            WHERE id = 1
            """
        )

        row = cursor.fetchone()

        if row is None:
            return None

        return dict(row)

    finally:
        connection.close()


def get_product(product_id: str) -> dict | None:
    """
    Retrieve one product using its UUID.
    """

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT *
            FROM products
            WHERE id = ?
            """,
            (product_id,)
        )

        row = cursor.fetchone()

        if row is None:
            return None

        return dict(row)

    finally:
        connection.close()




def list_products(
    category: str | None = None,
    orderable_only: bool = False,
    limit: int = 20,
) -> list[dict]:
    """
    Retrieve products with optional category and orderability filters.
    """

    # Validate category
    if category is not None:
        if not isinstance(category, str) or not category.strip():
            raise ValueError("Category must be a non-empty string.")

        # Normalize spaces between words
        category = " ".join(category.split())

        if not all(word.isalpha() for word in category.split()):
            raise ValueError(
                "Category must contain letters and spaces only."
            )

    # Validate orderable_only
    if type(orderable_only) is not bool:
        raise TypeError("orderable_only must be a Boolean.")

    # Validate result limit
    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError("Limit must be between 1 and 50.")

    query = "SELECT * FROM products"
    conditions = []
    parameters = []

    # Add category filter when provided
    if category is not None:
        conditions.append("LOWER(REPLACE(category, ' ', '')) = LOWER(?)")
        parameters.append(category.replace(" ", ""))
    # Add orderability filter when requested
    if orderable_only:
        conditions.append("is_orderable = 1")

    # Build the WHERE clause
    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    # Sort results and limit their number
    query += " ORDER BY name LIMIT ?"
    parameters.append(limit)

    connection = get_connection()

    try:
        rows = connection.execute(query, parameters).fetchall()
        return [dict(row) for row in rows]

    finally:
        connection.close()

def search_products(
    search_term: str,
    limit: int = 10,
) -> list[dict]:
    """
    Search products by name, description, or category.
    """

    # Validate search term
    if not isinstance(search_term, str) or not search_term.strip():
        raise ValueError("Search term cannot be empty.")

    # Normalize spaces between words
    term = " ".join(search_term.split())

    if len(term) > 100:
        raise ValueError("Search term cannot exceed 100 characters.")

    # Validate result limit
    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError("Limit must be between 1 and 50.")

    # Escape SQL LIKE wildcard characters
    term = term.replace("\\", "\\\\")
    term = term.replace("%", "\\%")
    term = term.replace("_", "\\_")

    term = term.replace(" ", "")
    pattern = f"%{term}%"

    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM products
            WHERE LOWER(REPLACE(name, ' ', '')) LIKE LOWER(?) ESCAPE '\\'
            OR LOWER(REPLACE(description, ' ', '')) LIKE LOWER(?) ESCAPE '\\'
            OR LOWER(REPLACE(category, ' ', '')) LIKE LOWER(?) ESCAPE '\\'
            ORDER BY name
            LIMIT ?
            """,
            (pattern, pattern, pattern, limit),
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()

def list_categories() -> list[str]:
    """
    Retrieve all unique product categories.
    """

    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT DISTINCT category
            FROM products
            ORDER BY category
            """
        ).fetchall()

        return [row["category"] for row in rows]

    finally:
        connection.close()
