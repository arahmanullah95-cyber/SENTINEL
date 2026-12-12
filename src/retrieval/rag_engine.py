
from src.retrieval.search import search_documents
from src.llm.ollama_client import generate_response


ABSTENTION_MESSAGE = (
    "The provided documents do not contain enough evidence to answer."
)

MAX_DISTANCE = 0.70
DEFAULT_TOP_K = 8


def build_evidence(matches):
    """Prepare retrieved passages and resolve their source metadata."""

    evidence = []
    sources = []

    for index, match in enumerate(matches, start=1):
        metadata = match.get("metadata", {})

        source = metadata.get("source", "Unknown source")
        page = metadata.get("page_number")

        if page not in (None, 0):
            reference = f"{source}, Page {page}"
        else:
            reference = source

        evidence.append({
            "evidence_id": f"E{index}",
            "text": match["text"],
            "source": source,
            "page_number": page,
            "reference": reference,
            "distance": match["distance"],
        })

        if reference not in sources:
            sources.append(reference)

    return evidence, sources


def format_context(evidence):
    """Format retrieved evidence for the language model."""

    return "\n\n".join(
        f"[{item['evidence_id']}]\n{item['text']}"
        for item in evidence
    )


def generate_initial_answer(question, context):
    """Generate a comprehensive answer from the retrieved evidence."""

    prompt = f"""
You are SENTINEL, a cybersecurity intelligence assistant.

Answer the user's question using ONLY the document evidence.

IMPORTANT INSTRUCTIONS:

1. Read ALL evidence passages before answering.
2. Identify every distinct action, recommendation, mitigation,
   and countermeasure relevant to the question.
3. Include ALL relevant actions supported by the evidence.
4. Do not stop after describing only the first few actions.
5. Preserve named procedures and technical terms used in the source.
6. If the evidence describes a sequence of actions, preserve that sequence.
7. Do not merge separate actions if doing so would lose information.
8. Do not invent actions or use outside knowledge.
9. Do not include unrelated recommendations.
10. If the evidence does not answer the question, respond exactly:
    "{ABSTENTION_MESSAGE}"

Before writing, check that you have considered every relevant passage.

DOCUMENT EVIDENCE:

{context}

USER QUESTION:

{question}

COMPREHENSIVE ANSWER:
"""

    return generate_response(prompt).strip()


def verify_and_complete_answer(question, context, draft_answer):
    """
    Verify the draft against the original evidence.

    The verification pass must restore relevant actions omitted
    from the initial answer without introducing unsupported claims.
    """

    verification_prompt = f"""
You are SENTINEL's evidence-completeness reviewer.

Your task is to check and correct an answer using ONLY the
original document evidence.

USER QUESTION:

{question}

ORIGINAL DOCUMENT EVIDENCE:

{context}

DRAFT ANSWER:

{draft_answer}

VERIFICATION INSTRUCTIONS:

1. Compare every statement in the draft with the evidence.
2. Identify relevant actions, steps, recommendations, and
   countermeasures that the draft has omitted.
3. Pay particular attention to named countermeasures and
   actions appearing in separate evidence passages.
4. Restore every relevant omitted action.
5. Preserve technical terms and important conditions from the source.
6. Remove claims that are not supported by the evidence.
7. Do not add general cybersecurity advice.
8. Do not shorten the answer by removing relevant actions.
9. Keep the answer clear and structured, using a numbered list
   when multiple actions are described.
10. If the evidence cannot answer the question, respond exactly:
    "{ABSTENTION_MESSAGE}"

Return ONLY the complete corrected answer.
Do not explain your verification process.
Do not include citations or evidence IDs.
"""

    corrected_answer = generate_response(
        verification_prompt
    ).strip()

    if not corrected_answer:
        return draft_answer

    return corrected_answer


def answer_question(question, top_k=DEFAULT_TOP_K):
    """Generate and verify an evidence-based answer."""

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    print("1. Searching the knowledge base...")

    matches = search_documents(
        question,
        top_k=top_k,
        max_distance=MAX_DISTANCE,
    )

    if not matches:
        return {
            "answer": ABSTENTION_MESSAGE,
            "sources": [],
            "evidence": [],
            "retrieved_chunks": 0,
            "abstained": True,
        }

    print(f"Retrieved {len(matches)} relevant passages.")

    evidence, sources = build_evidence(matches)
    context = format_context(evidence)

    print("2. Generating a comprehensive evidence-based answer...")

    draft_answer = generate_initial_answer(
        question,
        context,
    )

    if (
        not draft_answer
        or ABSTENTION_MESSAGE.lower() in draft_answer.lower()
    ):
        return {
            "answer": ABSTENTION_MESSAGE,
            "sources": [],
            "evidence": evidence,
            "retrieved_chunks": len(matches),
            "abstained": True,
        }

    print("3. Verifying answer completeness against the evidence...")

    answer = verify_and_complete_answer(
        question,
        context,
        draft_answer,
    )

    if (
        not answer
        or ABSTENTION_MESSAGE.lower() in answer.lower()
    ):
        return {
            "answer": ABSTENTION_MESSAGE,
            "sources": [],
            "evidence": evidence,
            "retrieved_chunks": len(matches),
            "abstained": True,
        }

    print("4. Evidence verification completed.")

    return {
        "answer": answer,
        "sources": sources,
        "evidence": evidence,
        "retrieved_chunks": len(matches),
        "abstained": False,
    }


if __name__ == "__main__":

    question = (
        "What specific actions should an organization take "
        "after discovering compromised hosts?"
    )

    result = answer_question(question)

    print("\n" + "=" * 60)
    print("SENTINEL — GENERATED ANSWER")
    print("=" * 60)

    print(result["answer"])

    print("\nSOURCE REFERENCES:")

    for source in result["sources"]:
        print(f"- {source}")

    print("\nRETRIEVED EVIDENCE:")

    for item in result["evidence"]:
        print(
            f"\n{item['evidence_id']} | "
            f"{item['reference']} | "
            f"Distance: {item['distance']:.4f}"
        )
        print(item["text"][:500])

    print(
        f"\nRetrieved passages: {result['retrieved_chunks']}"
    )
