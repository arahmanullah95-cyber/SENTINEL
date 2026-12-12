
from pathlib import Path
from pypdf import PdfReader


def load_text_file(file_path: str) -> dict:
    """Load a text document and return its content and metadata."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if path.suffix.lower() != ".txt":
        raise ValueError("Expected a .txt file.")

    content = path.read_text(encoding="utf-8-sig")

    return {
        "document_id": path.stem,
        "title": path.stem.replace("_", " ").title(),
        "source": str(path),
        "content": content,
        "file_type": "txt",
    }


def load_pdf_file(file_path: str) -> dict:
    """Extract text and page information from a PDF document."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Expected a .pdf file.")

    reader = PdfReader(str(path))

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""

        pages.append({
            "page_number": page_number,
            "text": page_text.strip(),
        })

    content = "\n\n".join(
        page["text"] for page in pages if page["text"]
    )

    return {
        "document_id": path.stem,
        "title": path.stem.replace("_", " ").title(),
        "source": str(path),
        "content": content,
        "file_type": "pdf",
        "pages": pages,
    }
