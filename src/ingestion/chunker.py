
import re


def split_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 100
) -> list[str]:
    """Create sentence-aware chunks with overlapping context."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid overlap value.")

    text = text.strip()

    if not text:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", text)
    sentences = [s.strip() for s in sentences if s.strip()]

    chunks = []
    current = []
    current_length = 0

    for sentence in sentences:
        # Split sentences that exceed the maximum chunk size.
        if len(sentence) > chunk_size:
            words = sentence.split()
            parts = []
            part = ""

            for word in words:
                candidate = f"{part} {word}".strip()

                if len(candidate) > chunk_size and part:
                    parts.append(part)
                    part = word
                else:
                    part = candidate

            if part:
                parts.append(part)
        else:
            parts = [sentence]

        for part in parts:
            separator = 1 if current else 0
            new_length = current_length + separator + len(part)

            if current and new_length > chunk_size:
                chunks.append(" ".join(current))

                # Retain previous complete sentences as overlap.
                overlap_sentences = []
                overlap_length = 0

                for previous in reversed(current):
                    required = len(previous) + (
                        1 if overlap_sentences else 0
                    )

                    if overlap_length + required > overlap:
                        break

                    overlap_sentences.insert(0, previous)
                    overlap_length += required

                current = overlap_sentences
                current_length = overlap_length

            if current:
                current_length += 1

            current.append(part)
            current_length += len(part)

    if current:
        chunks.append(" ".join(current))

    return chunks
