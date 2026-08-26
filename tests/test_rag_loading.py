from src.rag import load_documents


def test_load_documents():
    documents = load_documents()

    assert len(documents) > 0

    first = documents[0]

    assert "text" in first
    assert "heading" in first
    assert "filename" in first
    assert "status" in first
    assert "policy_authority" in first


def test_current_returns_policy_metadata():
    documents = load_documents()

    current = [
        doc for doc in documents
        if doc["filename"] == "01-returns-policy-current.md"
    ]

    assert len(current) > 0

    assert current[0]["document_id"] == "RET-2026-01"
    assert current[0]["status"] == "active"
    assert current[0]["policy_authority"] == "official"


def test_legacy_returns_policy_metadata():
    documents = load_documents()

    legacy = [
        doc for doc in documents
        if doc["filename"] == "02-returns-policy-legacy.md"
    ]

    assert len(legacy) > 0

    assert legacy[0]["document_id"] == "RET-2024-01"
    assert legacy[0]["status"] == "superseded"