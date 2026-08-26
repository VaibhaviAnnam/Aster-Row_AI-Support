from pathlib import Path
import re

import numpy as np
import yaml
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

load_dotenv()

KNOWLEDGE_BASE = Path(__file__).resolve().parent.parent / "knowledge-base"


embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# ---------------------------------------------------------
# Document Parsing
# ---------------------------------------------------------

def parse_document(path):
    """Read a Markdown file and extract front matter + body."""

    text = path.read_text(encoding="utf-8")

    metadata = {}
    body = text

    # Markdown front matter:
    #
    # ---
    # document_id: RET-2026-01
    # status: active
    # ---
    #
    if text.startswith("---"):
        parts = text.split("---", 2)

        if len(parts) == 3:
            try:
                metadata = yaml.safe_load(parts[1]) or {}
            except yaml.YAMLError:
                metadata = {}

            body = parts[2].strip()

    return metadata, body


# ---------------------------------------------------------
# Chunking
# ---------------------------------------------------------

def split_into_chunks(text):
    """Split Markdown content into sections based on headings."""

    sections = re.split(
        r"(?=^#{1,3}\s)",
        text,
        flags=re.MULTILINE
    )

    chunks = []

    for section in sections:
        section = section.strip()

        if not section:
            continue

        lines = section.splitlines()

        heading = "General"

        for line in lines:
            if re.match(r"^#{1,3}\s", line):
                heading = re.sub(r"^#{1,3}\s+", "", line).strip()
                break

        chunks.append({
            "heading": heading,
            "text": section
        })

    return chunks


# ---------------------------------------------------------
# Load Knowledge Base
# ---------------------------------------------------------

def load_documents():
    """Load all Markdown files from the knowledge base."""

    documents = []

    for path in sorted(KNOWLEDGE_BASE.glob("*.md")):

        metadata, body = parse_document(path)

        chunks = split_into_chunks(body)

        for chunk in chunks:

            documents.append({
                "text": chunk["text"],
                "heading": chunk["heading"],

                # Source information
                "filename": path.name,

                # Metadata
                "document_id": metadata.get("document_id"),
                "title": metadata.get("title"),
                "status": metadata.get("status"),
                "effective_date": metadata.get("effective_date"),
                "last_reviewed": metadata.get("last_reviewed"),
                "audience": metadata.get("audience"),
                "policy_authority": metadata.get("policy_authority"),
                "supersedes": metadata.get("supersedes"),
                "superseded_by": metadata.get("superseded_by"),
                 "customer_answering": metadata.get(
    "customer_answering",
    True
),
                 
            })

    return documents


# ---------------------------------------------------------
# Embeddings
# ---------------------------------------------------------

def create_embeddings(texts):
    """Create local embeddings for a list of texts."""

    if not texts:
        return np.array([])

    return embedding_model.encode(
        texts,
        convert_to_numpy=True
    )

# ---------------------------------------------------------
# Cosine Similarity
# ---------------------------------------------------------

def cosine_similarity(matrix, vector):
    """Calculate cosine similarity between matrix rows and vector."""

    matrix_norm = np.linalg.norm(
        matrix,
        axis=1,
        keepdims=True
    )

    vector_norm = np.linalg.norm(vector)

    # Prevent division by zero
    matrix_norm = np.maximum(matrix_norm, 1e-12)
    vector_norm = max(vector_norm, 1e-12)

    return (matrix @ vector) / (
        matrix_norm.flatten() * vector_norm
    )


# ---------------------------------------------------------
# RAG Retriever
# ---------------------------------------------------------

class RAGRetriever:

    def __init__(self):
        """Load documents and create their embeddings."""

        self.documents = load_documents()

        if not self.documents:
            raise RuntimeError(
                "No knowledge-base documents found."
            )

        texts = [
            document["text"]
            for document in self.documents
        ]

        self.embeddings = create_embeddings(texts)

    # -----------------------------------------------------
    # Retrieval
    # -----------------------------------------------------

    def retrieve(self, query, top_k=5):
        """
        Retrieve relevant knowledge-base passages.

        Active official documents receive a ranking boost.
        Superseded documents receive a penalty.
        """

        if not query or not query.strip():
            return []

        query_embedding = create_embeddings([query])[0]

        scores = cosine_similarity(
            self.embeddings,
            query_embedding
        )

        results = []

        for index, score in enumerate(scores):

            document = self.documents[index].copy()

            priority = 0.0

            # Prefer current/active content
            if document["status"] == "active":
                priority += 0.10

            # Prefer official policy content
            if document["policy_authority"] == "official":
                priority += 0.05

            # Penalize superseded documents
            if document["status"] == "superseded":
                priority -= 0.15

            document["score"] = float(score)

            document["ranking_score"] = float(
                score + priority
            )

            results.append(document)

        results.sort(
            key=lambda item: item["ranking_score"],
            reverse=True
        )

        return results[:top_k]


# ---------------------------------------------------------
# Simple Manual Test
# ---------------------------------------------------------

if __name__ == "__main__":

    retriever = RAGRetriever()

    results = retriever.retrieve(
        "How many days do I have to return an item?"
    )

    for result in results:

        print("=" * 70)

        print(
            f"File: {result['filename']}"
        )

        print(
            f"Heading: {result['heading']}"
        )

        print(
            f"Status: {result['status']}"
        )

        print(
            f"Authority: {result['policy_authority']}"
        )

        print(
            f"Similarity: {result['score']:.3f}"
        )

        print(
            f"Ranking Score: {result['ranking_score']:.3f}"
        )

        print()

        print(result["text"])