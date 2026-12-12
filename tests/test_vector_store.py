from pathlib import Path

from src.retrieval.vector_store import DB_PATH, PROJECT_ROOT


def test_chroma_database_path_is_anchored_to_project_root():
    expected_root = Path(__file__).resolve().parents[1]
    expected_path = expected_root / "data" / "processed" / "chroma_db"

    assert PROJECT_ROOT == expected_root
    assert DB_PATH == expected_path
    assert DB_PATH.is_absolute()
