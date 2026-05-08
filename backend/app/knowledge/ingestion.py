import os
import uuid
import fitz  # PyMuPDF
from bs4 import BeautifulSoup
from typing import List
from sqlalchemy.orm import Session
from ..models.database import Document
from .vector_store import vector_store
from ..config import settings
from ..utils.logging_config import logger
from curl_cffi import requests  # Use curl_cffi for better web scraping

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    # Simple sentence‑aware chunking
    sentences = text.replace('\n', ' ').split('. ')
    chunks = []
    current_chunk = []
    current_len = 0
    for sent in sentences:
        words = sent.split()
        if current_len + len(words) <= chunk_size:
            current_chunk.append(sent)
            current_len += len(words)
        else:
            if current_chunk:
                chunks.append('. '.join(current_chunk) + '.')
            current_chunk = [sent]
            current_len = len(words)
    if current_chunk:
        chunks.append('. '.join(current_chunk) + '.')
    return chunks if chunks else [text]

def extract_text_from_pdf(file_path: str) -> str:
    doc = fitz.open(file_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def extract_text_from_web(url: str) -> str:
    # Impersonate a real Chrome browser to bypass basic bot detection
    resp = requests.get(url, impersonate="chrome110", timeout=10)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, 'html.parser')
    for script in soup(["script", "style"]):
        script.decompose()
    text = soup.get_text(separator=' ')
    return ' '.join(text.split())

def ingest_document(source: str, source_type: str, title: str, user_id: int, db: Session) -> int:
    # Step 1: extract raw text (MUST define raw_text)
    if source_type == "pdf":
        if not os.path.exists(source):
            raise FileNotFoundError(f"PDF not found: {source}")
        raw_text = extract_text_from_pdf(source)
    elif source_type == "text":
        if not os.path.exists(source):
            raise FileNotFoundError(f"Text file not found: {source}")
        with open(source, 'r', encoding='utf-8') as f:
            raw_text = f.read()
    elif source_type == "web":
        raw_text = extract_text_from_web(source)
    else:
        raise ValueError("source_type must be 'pdf', 'text', or 'web'")

    # Step 2: chunk
    chunks = chunk_text(raw_text)
    if not chunks:
        raise ValueError("No text extracted from source")

    # Prepare metadata with user_id
    metadatas = [{"source": source, "source_type": source_type, "title": title} for _ in chunks]
    ids = [f"{title}_{i}_{uuid.uuid4().hex}" for i in range(len(chunks))]

    # Add to vector store with user_id
    vector_store.add_chunks(chunks, metadatas, ids, user_id=str(user_id))

    # Save document record with user_id
    doc_record = Document(title=title, source=source, source_type=source_type, user_id=user_id)
    db.add(doc_record)
    db.commit()
    db.refresh(doc_record)

    logger.info(f"Ingested document '{title}' for user {user_id} with {len(chunks)} chunks")
    return doc_record.id, len(chunks)

def delete_document(doc_id: int, user_id: int, db: Session):
    doc = db.query(Document).filter(Document.id == doc_id, Document.user_id == user_id).first()
    if not doc:
        raise ValueError("Document not found or not owned by user")
    deleted = vector_store.delete_by_filter({"source": doc.source, "user_id": str(user_id)})
    db.delete(doc)
    db.commit()
    logger.info(f"Deleted document '{doc.title}' (user {user_id}), removed {deleted} chunks")
    return deleted