"""
VERSION 1 - BRUTE FORCE retrieval (no AI model needed).

Idea: count how many important words from the question also appear in each
document. The document with the most shared words wins.

Easy to understand, but it only matches EXACT words:
"ship" does NOT match "shipping", and "cost" does NOT match "price".
That weakness is why the optimized ChromaDB version exists.
"""
import json
import re
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "products.json"

# Share of the question's words that must appear in a document to count as a match.
MIN_RELEVANCE = 0.3

STOP_WORDS = {
    "a", "an", "the", "is", "are", "do", "does", "did", "you", "your", "i", "me", "my",
    "to", "of", "in", "on", "for", "and", "or", "it", "this", "that", "what", "how",
    "much", "many", "can", "will", "there", "with", "at", "be", "have", "has", "over",
}


def load_documents():
    with open(DATA_FILE, encoding="utf-8") as file:
        return json.load(file)


def get_important_words(text):
    """Lowercase the text, keep only letters/numbers, drop boring words."""
    all_words = re.findall(r"[a-z0-9]+", text.lower())
    return {word for word in all_words if word not in STOP_WORDS}


def prepare():
    """Nothing to prepare - brute force reads the JSON file on every search."""
    print("Retriever: brute_force (plain word matching)")


def search(question, top_k=3):
    question_words = get_important_words(question)
    if not question_words:
        return []

    scored_documents = []
    for document in load_documents():
        document_words = get_important_words(document["text"])
        shared_words = question_words & document_words
        relevance = len(shared_words) / len(question_words)

        if relevance >= MIN_RELEVANCE:
            scored_documents.append(
                {"id": document["id"], "text": document["text"], "relevance": relevance}
            )

    scored_documents.sort(key=lambda item: item["relevance"], reverse=True)
    return scored_documents[:top_k]
