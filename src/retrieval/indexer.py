
from src.ingestion.pipeline import ingest_document
from src.retrieval.embeddings import load_embedding_model
from src.retrieval.vector_store import get_collection


def index_document(file_path):
    """Ingest, embed, and store a document in ChromaDB."""

    print("1. Extracting document chunks...")
    records = ingest_document(file_path)

    if not records:
        print("No text chunks found.")
        return 0

    print(f"Extracted {len(records)} chunks.")

    print("2. Loading embedding model...")
    model = load_embedding_model()

    print("3. Generating embeddings...")
    texts = [record["text"] for record in records]
    embeddings = model.encode(
        texts,
        show_progress_bar=True
    )

    print("4. Saving to ChromaDB...")
    collection = get_collection()

    add_count = 0
    batch_size = 100

    for start in range(0, len(records), batch_size):
        batch_records = records[start:start + batch_size]
        batch_embeddings = embeddings[start:start + batch_size]

        # Remove existing IDs so re-indexing is safe.
        collection.delete(
            ids=[record["chunk_id"] for record in batch_records]
        )

        from src.retrieval.vector_store import add_documents
        add_documents(collection, batch_records, batch_embeddings)

        add_count += len(batch_records)

    print(f"Successfully indexed {add_count} chunks.")
    print(f"Total records in database: {collection.count()}")

    return add_count
