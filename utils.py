from sentence_transformers import SentenceTransformer

def generate_embeddings(chunks: list[str]):
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return model.encode(chunks).tolist()