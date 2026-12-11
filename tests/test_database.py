
import sqlite3
import pytest

from business_mcp.database import (
    get_business,
    get_product,
    get_connection,
    list_products,
    search_products,
    list_categories,
)


BLUE_HAWAII_ID = "0d58b80a-0af5-4837-b844-a13560c5972d"


def test_get_business():
    business = get_business()

    assert business is not None
    assert business["name"] == "HYFUX MIXBAR"
    assert business["currency"] == "DZD"


def test_get_product():
    product = get_product(BLUE_HAWAII_ID)

    assert product is not None
    assert product["name"] == "Blue Hawaii"
    assert product["price"] == 250


def test_get_nonexistent_product():
    product = get_product(
        "00000000-0000-0000-0000-000000000000"
    )

    assert product is None


def test_list_products():
    products = list_products(
        category="Coffee",
        orderable_only=True,
        limit=5,
    )

    assert len(products) == 5

    for product in products:
        assert product["category"] == "Coffee"
        assert product["is_orderable"] == 1


def test_search_products():
    products = search_products("mocha")

    product_names = [product["name"] for product in products]

    assert "Mocha Frappe" in product_names
    assert "Mocha Macchiato" in product_names


def test_list_categories():
    categories = list_categories()

    assert len(categories) == 6
    assert "Coffee" in categories
    assert "Mocktails" in categories


def test_invalid_product_limit():
    with pytest.raises(ValueError):
        list_products(limit=51)


def test_empty_search_term():
    with pytest.raises(ValueError):
        search_products("")



def test_database_is_read_only():
    connection = get_connection()

    try:
        with pytest.raises(sqlite3.OperationalError):
            connection.execute(
                """
                UPDATE products
                SET price = 999
                WHERE id = ?
                """,
                (BLUE_HAWAII_ID,),
            )
    finally:
        connection.close()

    # Retrieve Blue Hawaii again
    product = get_product(BLUE_HAWAII_ID)

    # Make sure the product exists
    assert product is not None, "Blue Hawaii should exist"

    # Verify that its original price was preserved
    assert product["price"] == 250

@pytest.mark.parametrize(
    "category",
    [
        "Ice Coffee",
        "ice coffee",
        "ICE COFFEE",
        " Ice Coffee ",
        "Ice  Coffee",
        "Ice   Coffee",
    ],
)
def test_list_products_normalizes_category_spaces_and_case(category):
    products = list_products(category=category)

    assert len(products) > 0

    for product in products:
        assert product["category"] == "Ice Coffee"


@pytest.mark.parametrize(
    "search_term",
    [
        "mocha",
        "MOCHA",
        "MoChA",
        " mocha ",
        "  MOCHA  ",
    ],
)
def test_search_products_ignores_case_and_extra_spaces(search_term):
    products = search_products(search_term)

    product_names = [product["name"] for product in products]

    assert "Mocha Frappe" in product_names
    assert "Mocha Macchiato" in product_names


def test_search_products_normalizes_multiple_spaces():
    products = search_products("Ice  Coffee")

    assert len(products) > 0
    assert any(
        product["category"] == "Ice Coffee"
        for product in products
    )

@pytest.mark.parametrize(
    "category",
    ["IceCoffee", "icecoffee", "ICECOFFEE"],
)
def test_list_products_without_spaces(category):
    products = list_products(category=category)

    assert len(products) == 3
    assert all(p["category"] == "Ice Coffee" for p in products)


@pytest.mark.parametrize(
    "search_term",
    ["IceCoffee", "icecoffee", "ICECOFFEE"],
)
def test_search_products_without_spaces(search_term):
    products = search_products(search_term)

    assert len(products) == 3
    assert all(p["category"] == "Ice Coffee" for p in products)
