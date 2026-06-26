"""MCP resource definitions for ecommerce policies and catalog."""

RETURN_POLICY = """
## Return Policy

- Returns accepted within 30 days of delivery for physical items
- Digital products: refund within 7 days if unused
- Items must be in original condition with packaging
- Free return shipping for defective items
- Store credit or original payment method refund
- Gift returns receive store credit only (no price disclosed to gift recipient)
- VIP customers: extended 60-day return window
- Premium customers: 45-day return window
"""

SHIPPING_POLICY = """
## Shipping Policy

- Standard shipping: 5-7 business days ($4.99, free over $50)
- Express shipping: 2-3 business days ($12.99)
- Overnight shipping: next business day ($24.99)
- Digital products: instant delivery via email
- International shipping: 10-15 business days ($19.99)
- Order tracking available for all shipments
- Signature required for orders over $200
"""

FAQ = {
    "orders": "Track your order via the tracking number in your confirmation email. Status updates: pending > confirmed > processing > shipped > delivered.",
    "returns": "Start a return from your order page. We'll email a prepaid label within 24 hours. Refunds process in 3-5 business days.",
    "payments": "We accept all major credit cards, PayPal, and store credit. Subscriptions auto-renew unless cancelled.",
    "account": "Update your profile, manage addresses, and view order history from your account dashboard.",
    "shipping": "Free standard shipping on orders over $50. Express and overnight options available at checkout.",
}


def get_catalog_by_category(category: str) -> str:
    from ecommerce.mcp.tools import search_products
    products = search_products(category=category)
    if not products:
        return f"No products found in category: {category}"
    lines = [f"## {category.title()} Products\n"]
    for p in products:
        lines.append(f"- **{p['name']}** (${p['price']:.2f}) — {p['stock']} in stock")
    return "\n".join(lines)
