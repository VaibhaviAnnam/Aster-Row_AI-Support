from src.rag import RAGRetriever


retriever = RAGRetriever()

results = retriever.retrieve(
    "How many days do I have to return an item?",
    top_k=20
)

for i, result in enumerate(results, start=1):
    print("\n" + "=" * 70)
    print(f"RANK: {i}")
    print(f"FILE: {result['filename']}")
    print(f"HEADING: {result['heading']}")
    print(f"STATUS: {result['status']}")
    print(f"AUTHORITY: {result['policy_authority']}")
    print(f"SIMILARITY: {result['score']:.4f}")
    print(f"RANKING SCORE: {result['ranking_score']:.4f}")