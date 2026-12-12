
import pytest

from src.ingestion.chunker import split_text


def test_empty_text_returns_empty_list():
    assert split_text("") == []


def test_whitespace_returns_empty_list():
    assert split_text("   \n  ") == []


def test_text_produces_chunks():
    text = (
        "The security team detected suspicious login attempts. "
        "Investigators reviewed authentication logs."
    )

    chunks = split_text(text, chunk_size=100, overlap=30)

    assert len(chunks) > 0
    assert all(chunk.strip() for chunk in chunks)


def test_chunks_respect_maximum_size():
    text = (
        "The security team detected suspicious login attempts. "
        "The activity originated from an unknown IP address. "
        "Investigators reviewed authentication logs."
    )

    chunks = split_text(text, chunk_size=130, overlap=60)

    assert all(len(chunk) <= 130 for chunk in chunks)


def test_chunks_preserve_sentence_overlap():
    text = (
        "The security team detected suspicious login attempts. "
        "The activity originated from an unknown IP address. "
        "Investigators reviewed authentication logs. "
        "Multi-factor authentication was recommended."
    )

    chunks = split_text(text, chunk_size=130, overlap=60)

    assert len(chunks) > 1
    assert chunks[0].split(". ")[-1] in chunks[1]


def test_invalid_chunk_size_raises_error():
    with pytest.raises(ValueError):
        split_text("Security report.", chunk_size=0)


def test_invalid_overlap_raises_error():
    with pytest.raises(ValueError):
        split_text("Security report.", chunk_size=100, overlap=100)
