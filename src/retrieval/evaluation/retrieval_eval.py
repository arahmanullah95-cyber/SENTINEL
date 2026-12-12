import csv
from pathlib import Path

from src.retrieval.search import search_documents


PROJECT_ROOT = Path(__file__).resolve().parents[3]

TEST_CASES = [
    {
        "question": "How do QTFY actors gain initial access to victim networks?",
        "expected_page": 11,
    },
    {
        "question": "What tools do attackers use to maintain persistence?",
        "expected_page": 11,
    },
    {
        "question": "What should an organization do after discovering compromised hosts?",
        "expected_page": 34,
    },
    {
        "question": "Exploit Public-Facing Application T1190",
        "expected_page": 33,
    },
    {
        "question": "What indicators of compromise are discussed in the advisory?",
        "expected_page": 12,
    },
]


def evaluate_retrieval(top_k=3):
    hits = 0
    report_rows = []

    for test in TEST_CASES:
        results = search_documents(test["question"], top_k=top_k)

        retrieved_pages = [
            result["metadata"]["page_number"]
            for result in results
        ]

        matching_ranks = [
            rank
            for rank, page in enumerate(retrieved_pages, start=1)
            if page == test["expected_page"]
        ]

        hit = bool(matching_ranks)

        if hit:
            hits += 1

        expected_rank = matching_ranks[0] if matching_ranks else ""

        report_rows.append({
            "question": test["question"],
            "expected_page": test["expected_page"],
            "retrieved_pages": retrieved_pages,
            "expected_page_rank": expected_rank,
            f"hit_at_{top_k}": hit,
        })

        print("\nQuestion:", test["question"])
        print("Expected page:", test["expected_page"])
        print("Retrieved pages:", retrieved_pages)
        print("Expected page rank:", expected_rank)
        print("Hit:", hit)

    score = hits / len(TEST_CASES)

    report_path = PROJECT_ROOT / "data" / "processed" / "retrieval_evaluation.csv"
    report_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "question",
        "expected_page",
        "retrieved_pages",
        "expected_page_rank",
        f"hit_at_{top_k}",
    ]

    with report_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(report_rows)

    print("\n" + "=" * 45)
    print(f"Hit@{top_k}: {hits}/{len(TEST_CASES)}")
    print(f"Hit@{top_k} score: {score:.2%}")
    print("CSV report saved to:", report_path)
    print("=" * 45)


if __name__ == "__main__":
    evaluate_retrieval()
