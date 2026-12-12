"""
VERSION 2 - OPTIMIZED retrieval with ChromaDB (vector search).

Idea: turn every document into a list of numbers (an "embedding") that captures
its MEANING. Turn the question into numbers too, then find the closest documents.
So "How much does the kettle cost?" matches "The Pour-Over Kettle costs Rs 2,499"
even if the words are different.

The first run downloads a small embedding model (about 80 MB). After that it is cached.
"""
import json
from pathlib import Path

import chromadb

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_ROOT / "data" / "products.json"
CHROMA_FOLDER = PROJECT_ROOT / "chroma_db"

# Cosine similarity must be at least this high (0 = unrelated, 1 = identical meaning).
MIN_RELEVANCE = 0.30

chroma_client = chromadb.PersistentClient(path=str(CHROMA_FOLDER))
product_collection = chroma_client.get_or_create_collection(
    name="brewbuddy_products",
    metadata={"hnsw:space": "cosine"},
)


def prepare():
    """Fill the vector database once (skipped if it already has our documents)."""
    with open(DATA_FILE, encoding="utf-8") as file:
        documents = json.load(file)

    if product_collection.count() != len(documents):
        # Start clean so edits to products.json are picked up.
        existing = product_collection.get()["ids"]
        if existing:
            product_collection.delete(ids=existing)
        product_collection.add(
            ids=[document["id"] for document in documents],
            documents=[document["text"] for document in documents],
        )
    print(f"Retriever: vector (ChromaDB) with {product_collection.count()} documents")


def search(question, top_k=3):
    result = product_collection.query(query_texts=[question], n_results=top_k)

    matches = []
    for doc_id, text, distance in zip(
        result["ids"][0], result["documents"][0], result["distances"][0]
    ):
        relevance = 1 - distance  # cosine distance -> similarity
        if relevance >= MIN_RELEVANCE:
            matches.append({"id": doc_id, "text": text, "relevance": relevance})
    return matches
