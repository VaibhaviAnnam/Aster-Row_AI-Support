from pathlib import Path
import json
import re


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

ORDERS_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "orders.json"
)


# ---------------------------------------------------------
# Load Orders
# ---------------------------------------------------------

def load_orders():
    """Load mock orders from the JSON file."""

    with ORDERS_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return data.get("orders", [])


# ---------------------------------------------------------
# Order ID Normalization
# ---------------------------------------------------------

def normalize_order_id(order_id):
    """
    Normalize harmless formatting differences.

    Examples:
        ORD-1007
        ord-1007
         ORD-1007
    """

    if not isinstance(order_id, str):
        return None

    order_id = order_id.strip().upper()

    if not re.fullmatch(r"ORD-\d+", order_id):
        return None

    return order_id


# ---------------------------------------------------------
# Safe Customer-Facing Result
# ---------------------------------------------------------

def sanitize_order(order):
    """
    Return only information that is safe for customers.

    Internal fields such as email, address, risk score,
    warehouse notes, and support tags are never returned.
    """

    status = order.get("status")

    result = {
        "order_id": order.get("order_id"),
        "status": status,
        "customer_safe_message": order.get(
            "customer_safe_message"
        ),
    }

    # Only expose shipping information when appropriate.
    if status in {"shipped", "delayed", "exception"}:

        if order.get("carrier"):
            result["carrier"] = order["carrier"]

        if order.get("tracking_number"):
            result["tracking_number"] = order["tracking_number"]

    # ETA is only meaningful for active delivery statuses.
    if status in {"shipped", "delayed"}:

        if order.get("estimated_delivery"):
            result["estimated_delivery"] = (
                order["estimated_delivery"]
            )

    return result


# ---------------------------------------------------------
# Order Lookup
# ---------------------------------------------------------

def lookup_order(order_id):
    """
    Look up an order safely.

    Returns a customer-safe result or an error object.
    """

    normalized_id = normalize_order_id(order_id)

    if normalized_id is None:
        return {
            "success": False,
            "error": "invalid_order_id",
            "message": (
                "Please provide a valid order ID such as ORD-1007."
            ),
        }

    orders = load_orders()

    for order in orders:

        if order.get("order_id") == normalized_id:

            return {
                "success": True,
                "order": sanitize_order(order),
            }

    return {
        "success": False,
        "error": "order_not_found",
        "message": (
            f"No order was found for {normalized_id}."
        ),
    }