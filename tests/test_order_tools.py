from src.order_tools import lookup_order


def test_lookup_valid_order():
    result = lookup_order("ORD-1007")

    assert result["success"] is True
    assert result["order"]["order_id"] == "ORD-1007"
    assert result["order"]["status"] == "shipped"


def test_lookup_is_case_insensitive():
    result = lookup_order(" ord-1007 ")

    assert result["success"] is True
    assert result["order"]["order_id"] == "ORD-1007"


def test_unknown_order():
    result = lookup_order("ORD-9999")

    assert result["success"] is False
    assert result["error"] == "order_not_found"


def test_invalid_order_id():
    result = lookup_order("hello")

    assert result["success"] is False
    assert result["error"] == "invalid_order_id"


def test_internal_fields_are_not_exposed():
    result = lookup_order("ORD-1007")

    assert result["success"] is True

    order = result["order"]

    assert "email" not in order
    assert "shipping_address" not in order
    assert "internal" not in order
    assert "risk_score" not in order
    assert "warehouse_note" not in order
    assert "support_tags" not in order


def test_cancelled_order_does_not_expose_stale_shipping_data():
    result = lookup_order("ORD-1004")

    assert result["success"] is True

    order = result["order"]

    assert order["status"] == "cancelled"

    assert "carrier" not in order
    assert "tracking_number" not in order
    assert "estimated_delivery" not in order


def test_no_eta_is_not_invented():
    result = lookup_order("ORD-1011")

    assert result["success"] is True

    order = result["order"]

    assert order["status"] == "shipped"
    assert "estimated_delivery" not in order


def test_exception_order_has_no_invented_eta():
    result = lookup_order("ORD-1010")

    assert result["success"] is True

    order = result["order"]

    assert order["status"] == "exception"
    assert "estimated_delivery" not in order