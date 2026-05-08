import chromadb
from chromadb.config import Settings as ChromaSettings
from ..config import settings
from .embedding import embed_text

class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
        self.collection = self.client.get_or_create_collection(
            name="knowledge_base",
            embedding_function=None   # we provide embeddings manually
        )
    
    def add_chunks(self, chunks: list, metadatas: list, ids: list, user_id: str):
        # Add user_id to each metadata dict
        for meta in metadatas:
            meta["user_id"] = user_id
        embeddings = [embed_text(chunk) for chunk in chunks]
        self.collection.add(
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )
    
    def query(self, query_text: str, user_id: str, n_results: int = 5):
        query_embedding = embed_text(query_text)
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            include=["documents", "metadatas", "distances"],
            where={"user_id": user_id}   # filter by user
        )
        return results
    
    def delete_by_filter(self, filter_dict: dict):
        # ChromaDB delete by metadata filter
        ids_to_delete = self.collection.get(where=filter_dict)['ids']
        if ids_to_delete:
            self.collection.delete(ids=ids_to_delete)
        return len(ids_to_delete)

vector_store = VectorStore()