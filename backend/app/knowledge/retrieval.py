from .vector_store import vector_store

def retrieve_context(query: str, top_k: int = 5):
    results = vector_store.query(query, n_results=top_k)
    documents = results['documents'][0] if results['documents'] else []
    metadatas = results['metadatas'][0] if results['metadatas'] else []
    distances = results['distances'][0] if results['distances'] else []
    return documents, metadatas, distances