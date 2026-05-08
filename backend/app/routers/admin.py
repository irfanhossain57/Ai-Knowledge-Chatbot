import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from ..models.database import SessionLocal, Document
from ..models.schemas import DocumentUploadResponse
from ..auth.dependencies import get_current_user, get_db
from ..knowledge.ingestion import ingest_document, delete_document
from ..config import settings
from ..utils.logging_config import logger

router = APIRouter(prefix="/admin", tags=["Admin"], dependencies=[Depends(get_current_user)])

@router.post("/upload-pdf", response_model=DocumentUploadResponse)
async def upload_pdf(
    file: UploadFile = File(...),
    title: str = Form(...),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        doc_id, chunks = ingest_document(file_path, "pdf", title, current_user.id, db)
        return DocumentUploadResponse(message="PDF ingested successfully", document_id=doc_id, chunks_indexed=chunks)
    except Exception as e:
        logger.error(f"Ingestion failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload-text")
async def upload_text(
    file: UploadFile = File(...),
    title: str = Form(...),
    current_user = Depends(get_current_user),   # ADDED
    db: Session = Depends(get_db)
):
    if not file.filename.endswith('.txt'):
        raise HTTPException(status_code=400, detail="Only .txt files allowed")
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    doc_id, chunks = ingest_document(file_path, "text", title, current_user.id, db)  # FIXED
    return {"message": "Text file ingested", "document_id": doc_id, "chunks_indexed": chunks}

@router.post("/webpage")
async def add_webpage(
    url: str,
    title: str,
    current_user = Depends(get_current_user),   # ADDED
    db: Session = Depends(get_db)
):
    try:
        doc_id, chunks = ingest_document(url, "web", title, current_user.id, db)  # FIXED
        return {"message": "Webpage ingested", "document_id": doc_id, "chunks_indexed": chunks}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/documents")
def list_documents(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    docs = db.query(Document).filter(Document.user_id == current_user.id).all()
    return [{"id": d.id, "title": d.title, "source": d.source, "type": d.source_type, "uploaded": d.uploaded_at} for d in docs]

@router.delete("/document/{doc_id}")
def remove_document(
    doc_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        deleted_chunks = delete_document(doc_id, current_user.id, db)
        return {"message": f"Document deleted, {deleted_chunks} chunks removed"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))