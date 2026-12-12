
import chromadb


DB_PATH = "data/processed/chroma_db"
COLLECTION_NAME = "sentinel_documents"


def get_collection():
    """Create or open the persistent document collection."""
    client = chromadb.PersistentClient(path=DB_PATH)

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    return collection


def add_documents(collection, records, embeddings):
    """Store document chunks and their embeddings."""
    collection.add(
        ids=[record["chunk_id"] for record in records],
        documents=[record["text"] for record in records],
        embeddings=embeddings.tolist(),
        metadatas=[
            {
                "document_id": record["document_id"],
                "title": record["title"],
                "source": record["source"],
                "file_type": record["file_type"],
                "page_number": record.get("page_number", 0),
            }
            for record in records
        ]
    )
