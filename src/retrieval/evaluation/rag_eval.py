
import re

from src.retrieval.search import search_documents
from src.retrieval.rag_engine import (
    answer_question,
    ABSTENTION_MESSAGE,
    MAX_DISTANCE,
    DEFAULT_TOP_K,
)


# --------------------------------------------------
# EVALUATION TEST CASES
# --------------------------------------------------

TEST_CASES = [
    {
        "name": "QTFY initial access",
        "question": "How do QTFY actors gain initial access to victim networks?",
        "expected_pages": [11],
        "required_terms": [
            "zero-day",
        ],
        "should_abstain": False,
    },
    {
        "name": "Compromised-host response",
        "question": (
            "What specific actions should an organization take "
            "after discovering compromised hosts?"
        ),
        "expected_pages": [34],
        "required_terms": [
            "isolate",
            "threat hunting",
            "report",
            "eviction countermeasures",
        ],
        "should_abstain": False,
    },
    {
        "name": "Unsupported question",
        "question": "What is the capital of France?",
        "expected_pages": [],
        "required_terms": [],
        "should_abstain": True,
    },
]


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def extract_pages(references):
    """Extract page numbers from source references."""

    pages = set()

    for reference in references:
        match = re.search(r"Page\s*:?\s*(\d+)", reference)

        if match:
            pages.add(int(match.group(1)))

    return pages


def check_required_terms(answer, required_terms):
    """Check whether all required terms appear in the answer."""

    answer_lower = answer.lower()

    missing_terms = [
        term
        for term in required_terms
        if term.lower() not in answer_lower
    ]

    return missing_terms


# --------------------------------------------------
# MAIN EVALUATION
# --------------------------------------------------

def run_evaluation():

    results = []

    print("\n" + "=" * 70)
    print("SENTINEL — RAG QUALITY EVALUATION")
    print("=" * 70)

    for index, test in enumerate(TEST_CASES, start=1):

        print(f"\nTEST {index}: {test['name']}")
        print("-" * 70)

        # STEP 1: Retrieve relevant evidence.
        matches = search_documents(
            test["question"],
            top_k=DEFAULT_TOP_K,
            max_distance=MAX_DISTANCE,
        )

        print("\n--- RETRIEVED EVIDENCE ---")

        for evidence_index, match in enumerate(matches, start=1):

            metadata = match.get("metadata", {})

            print(
                f"\nE{evidence_index} | "
                f"Page: {metadata.get('page_number')} | "
                f"Distance: {match['distance']:.4f}"
            )

            print(match["text"])

        print("\n--- END RETRIEVED EVIDENCE ---")

        retrieved_pages = {
            match["metadata"].get("page_number")
            for match in matches
            if match["metadata"].get("page_number") not in (None, 0)
        }

        # STEP 2: Generate the answer.
        result = answer_question(
            test["question"],
            top_k=DEFAULT_TOP_K,
        )

        answer = result["answer"]
        references = result["sources"]

        cited_pages = extract_pages(references)

        is_abstention = (
            answer.strip() == ABSTENTION_MESSAGE
        )

        # Initialise metrics.
        retrieval_hit = None
        citation_validity = None
        completeness_pass = None
        missing_terms = []

        # STEP 3: Evaluate answerable questions.
        if not test["should_abstain"]:

            # Retrieval evaluation.
            retrieval_hit = bool(
                retrieved_pages.intersection(
                    test["expected_pages"]
                )
            )

            # Source validity evaluation.
            citation_validity = (
                bool(references)
                and cited_pages.issubset(retrieved_pages)
            )

            # Answer completeness evaluation.
            missing_terms = check_required_terms(
                answer,
                test["required_terms"],
            )

            completeness_pass = (
                not is_abstention
                and len(missing_terms) == 0
            )

            abstention_pass = not is_abstention

        # STEP 4: Evaluate unsupported question.
        else:

            abstention_pass = (
                is_abstention
                and len(matches) == 0
            )

        # STEP 5: Save results.
        test_result = {
            "name": test["name"],
            "retrieval_hit": retrieval_hit,
            "citation_validity": citation_validity,
            "completeness": completeness_pass,
            "abstention": abstention_pass,
        }

        results.append(test_result)

        # STEP 6: Display answer and metrics.
        print("\nRetrieved passages:", len(matches))
        print("Retrieved pages:", sorted(retrieved_pages))
        print("Source references:", references)

        print("\nGENERATED ANSWER:")
        print(answer)

        print("\nMETRICS:")

        print(
            f"Retrieval Hit@{DEFAULT_TOP_K}:",
            "N/A" if retrieval_hit is None
            else "PASS" if retrieval_hit else "FAIL"
        )

        print(
            "Source validity:",
            "N/A" if citation_validity is None
            else "PASS" if citation_validity else "FAIL"
        )

        print(
            "Answer completeness:",
            "N/A" if completeness_pass is None
            else "PASS" if completeness_pass else "FAIL"
        )

        print(
            "Abstention behaviour:",
            "PASS" if abstention_pass else "FAIL"
        )

        if missing_terms:
            print("Missing required terms:", missing_terms)

    # --------------------------------------------------
    # FINAL EVALUATION SUMMARY
    # --------------------------------------------------

    print("\n" + "=" * 70)
    print("SENTINEL — EVALUATION SUMMARY")
    print("=" * 70)

    metrics = [
        (f"Retrieval Hit@{DEFAULT_TOP_K}", "retrieval_hit"),
        ("Source validity", "citation_validity"),
        ("Answer completeness", "completeness"),
        ("Abstention behaviour", "abstention"),
    ]

    for label, key in metrics:

        applicable = [
            result[key]
            for result in results
            if result[key] is not None
        ]

        if not applicable:
            print(f"{label}: N/A")
            continue

        passed = sum(applicable)
        total = len(applicable)
        score = (passed / total) * 100

        print(
            f"{label}: {passed}/{total} ({score:.1f}%)"
        )

    print("\nEvaluation completed.")


if __name__ == "__main__":
    run_evaluation()
