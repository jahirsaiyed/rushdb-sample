"""MCP server entry point for the ecommerce backend."""

from mcp.server.fastmcp import FastMCP

from ecommerce.mcp import tools, resources

mcp = FastMCP("ecommerce", instructions="Ecommerce backend with order, product, return, and shipping management.")


# --- Tools ---
@mcp.tool()
def get_customer(customer_id: str = "", email: str = "") -> dict:
    """Look up a customer by ID or email."""
    return tools.get_customer(customer_id=customer_id, email=email)


@mcp.tool()
def get_customer_orders(customer_id: str, status: str = "", limit: int = 20) -> list[dict]:
    """List all orders for a customer."""
    return tools.get_customer_orders(customer_id, status, limit)


@mcp.tool()
def get_order(order_id: str) -> dict:
    """Get full order details with items."""
    return tools.get_order(order_id)


@mcp.tool()
def update_order_status(order_id: str, status: str, reason: str = "") -> dict:
    """Change order status."""
    return tools.update_order_status(order_id, status, reason)


@mcp.tool()
def cancel_order(order_id: str, reason: str = "") -> dict:
    """Cancel an order."""
    return tools.cancel_order(order_id, reason)


@mcp.tool()
def get_shipment(shipment_id: str = "", order_id: str = "") -> dict | list[dict]:
    """Track a shipment by ID or order ID."""
    return tools.get_shipment(shipment_id=shipment_id, order_id=order_id)


@mcp.tool()
def search_products(query: str = "", category: str = "", type: str = "", max_price: float = 0) -> list[dict]:
    """Search the product catalog."""
    return tools.search_products(query, category, type, max_price)


@mcp.tool()
def get_product(product_id: str) -> dict:
    """Get product details."""
    return tools.get_product(product_id)


@mcp.tool()
def check_stock(product_id: str) -> dict:
    """Check product availability."""
    return tools.check_stock(product_id)


@mcp.tool()
def create_return(order_id: str, reason: str) -> dict:
    """Initiate a return."""
    return tools.create_return(order_id, reason)


@mcp.tool()
def update_return_status(return_id: str, status: str, refund_amount: float = 0) -> dict:
    """Update return status."""
    return tools.update_return_status(return_id, status, refund_amount)


@mcp.tool()
def get_customer_returns(customer_id: str) -> list[dict]:
    """List customer's return history."""
    return tools.get_customer_returns(customer_id)


@mcp.tool()
def get_subscription(subscription_id: str = "", customer_id: str = "") -> dict | list[dict]:
    """Get subscription details."""
    return tools.get_subscription(subscription_id=subscription_id, customer_id=customer_id)


@mcp.tool()
def update_subscription(subscription_id: str, action: str) -> dict:
    """Modify subscription: pause, cancel, or resume."""
    return tools.update_subscription(subscription_id, action)


@mcp.tool()
def create_support_ticket(customer_id: str, priority: str, category: str, summary: str, order_id: str = "") -> dict:
    """Escalate to a human agent."""
    return tools.create_support_ticket(customer_id, priority, category, summary, order_id)


@mcp.tool()
def apply_discount(customer_id: str, amount: float, reason: str, type: str = "one_time") -> dict:
    """Apply a discount or credit to a customer."""
    return tools.apply_discount(customer_id, amount, reason, type)


# --- Resources ---
@mcp.resource("ecommerce://policies/returns")
def return_policy() -> str:
    """Return policy document."""
    return resources.RETURN_POLICY


@mcp.resource("ecommerce://policies/shipping")
def shipping_policy() -> str:
    """Shipping policy document."""
    return resources.SHIPPING_POLICY


@mcp.resource("ecommerce://faq/{topic}")
def faq(topic: str) -> str:
    """FAQ by topic."""
    return resources.FAQ.get(topic, f"No FAQ found for topic: {topic}")


@mcp.resource("ecommerce://catalog/{category}")
def catalog(category: str) -> str:
    """Product catalog by category."""
    return resources.get_catalog_by_category(category)


if __name__ == "__main__":
    mcp.run()
