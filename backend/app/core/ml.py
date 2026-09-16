from sentence_transformers import SentenceTransformer
from app.core.config import settings

class EmbeddingService:
    def __init__(self):
        self._model = None

    def load_model(self):
        """Loads the model into RAM during server startup."""
        print(f"Loading embedding model '{settings.EMBEDDING_MODEL_NAME}' into RAM...")
        self._model = SentenceTransformer(settings.EMBEDDING_MODEL_NAME)
        print("Embedding model loaded successfully and ready for requests.")

    def generate_embeddings(self, chunks: str|list[str]) -> list[list[float]]:
        """Uses the already-loaded in-memory model to encode text."""
        if self._model is None:
            raise RuntimeError("Embedding model has not been loaded into memory!")
        return self._model.encode(chunks).tolist()

embedding_service = EmbeddingService()