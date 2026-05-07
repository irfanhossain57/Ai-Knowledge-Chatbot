from sentence_transformers import SentenceTransformer

_model = None

def get_embedding_model():
    global _model
    if _model is None:
        # Lightweight multilingual model (works well for English & others)
        _model = SentenceTransformer('all-MiniLM-L6-v2')
    return _model

def embed_text(text: str):
    model = get_embedding_model()
    return model.encode(text).tolist()