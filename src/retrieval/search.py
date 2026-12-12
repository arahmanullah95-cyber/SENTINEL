
from functools import lru_cache

from src.retrieval.embeddings import load_embedding_model
from src.retrieval.vector_store import get_collection


@lru_cache(maxsize=1)
def get_embedding_model():
    """Load the embedding model once and reuse it."""
    return load_embedding_model()


def search_documents(
    query: str,
    top_k: int = 8,
    max_distance: float | None = None,
):
    """
    Retrieve relevant document passages using semantic similarity.

    ChromaDB uses cosine distance:
    - Lower distance means a closer semantic match.
    - Higher distance means a weaker match.

    max_distance optionally filters weak matches.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    if max_distance is not None and not 0 <= max_distance <= 2:
        raise ValueError("max_distance must be between 0 and 2.")

    model = get_embedding_model()
    collection = get_collection()

    query_embedding = model.encode(query)

    total_documents = collection.count()

    if total_documents == 0:
        return []

    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=min(top_k, total_documents),
        include=["documents", "metadatas", "distances"],
    )

    matches = []

    for index, document in enumerate(results["documents"][0]):

        distance = results["distances"][0][index]

        if max_distance is not None and distance > max_distance:
            continue

        matches.append({
            "text": document,
            "metadata": results["metadatas"][0][index],
            "distance": float(distance),
        })

    return matches
