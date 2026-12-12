
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:3b"


def generate_response(prompt: str) -> str:
    """Generate a response using the local Ollama model."""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_predict": 1200,
            "repeat_penalty": 1.1,
        },
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=240,
    )

    response.raise_for_status()

    return response.json()["response"].strip()


if __name__ == "__main__":

    test_prompt = "Explain RAG in two sentences."
    answer = generate_response(test_prompt)

    print("\nSENTINEL LLM TEST")
    print("-" * 40)
    print(answer)
