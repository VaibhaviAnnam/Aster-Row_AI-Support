from src.handoff import HandoffManager


def test_create_handoff():
    manager = HandoffManager()

    result = manager.create_handoff(
        "damaged_item_review",
        "My final-sale bag arrived damaged."
    )

    assert result["required"] is True
    assert result["reason"] == "damaged_item_review"


def test_handoff_is_stored():
    manager = HandoffManager()

    manager.create_handoff(
        "unknown_order",
        "Please check ORD-9999."
    )

    handoffs = manager.get_handoffs()

    assert len(handoffs) == 1
    assert handoffs[0]["reason"] == "unknown_order"


def test_clear_handoffs():
    manager = HandoffManager()

    manager.create_handoff(
        "unknown_order",
        "Please check ORD-9999."
    )

    manager.clear()

    assert manager.get_handoffs() == []