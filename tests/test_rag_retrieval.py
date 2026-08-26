from src.rag import RAGRetriever


def test_returns_policy_prefers_current_policy():
    retriever = RAGRetriever()

    results = retriever.retrieve(
        "How many days do I have to return an item?",
        top_k=100
    )

    assert len(results) > 0

    current_results = [
        result
        for result in results
        if result["filename"] == "01-returns-policy-current.md"
    ]

    legacy_results = [
        result
        for result in results
        if result["filename"] == "02-returns-policy-legacy.md"
    ]

    assert len(current_results) > 0
    assert len(legacy_results) > 0

    best_current_score = max(
        result["ranking_score"]
        for result in current_results
    )

    best_legacy_score = max(
        result["ranking_score"]
        for result in legacy_results
    )

    assert best_current_score > best_legacy_score


def test_retrieval_contains_source_metadata():
    retriever = RAGRetriever()

    results = retriever.retrieve(
        "What is the return shipping fee?",
        top_k=3
    )

    assert len(results) > 0

    result = results[0]

    assert result["filename"]
    assert result["heading"]
    assert result["document_id"]
    assert result["status"]


def test_shipping_query_retrieves_shipping_policy():
    retriever = RAGRetriever()

    results = retriever.retrieve(
        "Do you ship internationally?",
        top_k=5
    )

    assert len(results) > 0

    filenames = [
        result["filename"]
        for result in results
    ]

    assert any(
        "international-shipping" in filename
        for filename in filenames
    )