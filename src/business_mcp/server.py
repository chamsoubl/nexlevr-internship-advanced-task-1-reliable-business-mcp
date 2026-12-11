
from business_mcp.observability import log_tool_call

from business_mcp.security import SlidingWindowRateLimiter

from uuid import UUID

from mcp.server import MCPServer

from business_mcp.database import (
    get_business,
    get_product as fetch_product,
    list_products as fetch_products,
    search_products as search_catalog_products,
    list_categories as fetch_categories,
)
# Create the MCP server
server = MCPServer("HYFUX Business MCP")

# Global rate limiter shared by all MCP tools
RATE_LIMITER = SlidingWindowRateLimiter(
    max_requests=30,
    window_seconds=60,
)

# Register our first MCP tool
@server.tool(
    name="get_business_info",
    description="Retrieve the business name and currency of HYFUX MIXBAR.",
    structured_output=True,
)
@log_tool_call

def get_business_info() -> dict[str, str]:
    """
    Return the business information from the database.
    """

    RATE_LIMITER.check()
    
    business = get_business()

    if business is None:
        raise RuntimeError("Business information was not found.")

    return business

@server.tool(
    name="get_product",
    description="Retrieve a HYFUX MIXBAR product using its UUID.",
    structured_output=True,
)
@log_tool_call

def get_product_info(product_id: str) -> dict[str, str | int]:
    """
    Retrieve one product using its unique identifier.
    """

    RATE_LIMITER.check()

    # Validate the product ID
    try:
        normalized_id = str(UUID(product_id))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("A valid product UUID is required.") from None

    product = fetch_product(normalized_id)

    if product is None:
        return {"error": f"Product not found: {product_id}"}

    return product


# TOOL 3: List business products
@server.tool(
    name="list_products",
    description=(
        "List HYFUX MIXBAR products. "
        "Supports filtering by category, orderability, and result limit."
    ),
    structured_output=True,
)
@log_tool_call

def list_products_tool(
    category: str | None = None,
    orderable_only: bool = False,
    limit: int = 20,
) -> list[dict[str, str | int]]:
    """Return products matching the requested filters."""

    RATE_LIMITER.check()
    
    products = fetch_products(
        category=category,
        orderable_only=orderable_only,
        limit=limit,
    )

    return products


# TOOL 4: Search products
@server.tool(
    name="search_products",
    description=(
        "Search HYFUX MIXBAR products by name, "
        "description, or category."
    ),
    structured_output=True,
)
@log_tool_call

def search_products_tool(
    search_term: str,
    limit: int = 10,
) -> list[dict[str, str | int]]:
    """Search the business product catalog."""

    RATE_LIMITER.check()

    results = search_catalog_products(
        search_term=search_term,
        limit=limit,
    )

    return results


# TOOL 5: List product categories
@server.tool(
    name="list_categories",
    description="Retrieve all available product categories from HYFUX MIXBAR.",
    structured_output=True,
)
@log_tool_call

def list_categories_tool() -> list[str]:
    """Return all unique product categories."""

    RATE_LIMITER.check()
    
    categories = fetch_categories()

    return categories


# Start the server when this file is executed directly
if __name__ == "__main__":
    server.run(transport="stdio")



