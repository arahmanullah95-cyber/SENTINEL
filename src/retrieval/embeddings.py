
from sentence_transformers import SentenceTransformer


MODEL_NAME = "all-MiniLM-L6-v2"


def load_embedding_model():
    """Load the sentence embedding model."""
    return SentenceTransformer(MODEL_NAME)


def generate_embedding(model, text):
    """Convert text into a numerical embedding."""
    return model.encode(text)
