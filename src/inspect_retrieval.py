
from src.retrieval.search import search_documents


QUESTIONS = [
    "How do QTFY actors gain initial access to victim networks?",
    "What specific actions should an organization take after discovering compromised hosts?",
    "What is the capital of France?",
]


for question in QUESTIONS:

    print("\n" + "=" * 75)
    print("QUESTION:", question)
    print("=" * 75)

    matches = search_documents(question, top_k=8)

    if not matches:
        print("No results found.")
        continue

    for index, match in enumerate(matches, start=1):

        metadata = match["metadata"]

        print(
            f"\n{index}. "
            f"Distance: {match['distance']:.4f} | "
            f"Page: {metadata.get('page_number', 'Unknown')}"
        )

        print(match["text"][:350].replace("\n", " "))
