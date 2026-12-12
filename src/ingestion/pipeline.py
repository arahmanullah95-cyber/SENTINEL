
from pathlib import Path

from src.ingestion.loader import load_text_file, load_pdf_file
from src.ingestion.chunker import split_text


def ingest_document(file_path: str) -> list[dict]:
    """
    Load a TXT or PDF document, split it into chunks,
    and preserve document metadata and PDF page references.
    """

    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".txt":
        document = load_text_file(file_path)

    elif extension == ".pdf":
        document = load_pdf_file(file_path)

    else:
        raise ValueError("Only TXT and PDF files are supported.")

    records = []

    if document["file_type"] == "pdf":
        for page in document["pages"]:
            page_chunks = split_text(page["text"])

            for chunk in page_chunks:
                records.append({
                    "chunk_id": f"{document['document_id']}_chunk_{len(records) + 1}",
                    "document_id": document["document_id"],
                    "title": document["title"],
                    "source": document["source"],
                    "file_type": "pdf",
                    "page_number": page["page_number"],
                    "text": chunk,
                })

    else:
        chunks = split_text(document["content"])

        for index, chunk in enumerate(chunks):
            records.append({
                "chunk_id": f"{document['document_id']}_chunk_{index + 1}",
                "document_id": document["document_id"],
                "title": document["title"],
                "source": document["source"],
                "file_type": "txt",
                "chunk_index": index,
                "text": chunk,
            })

    return records
