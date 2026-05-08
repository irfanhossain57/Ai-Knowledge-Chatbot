from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..models.schemas import ChatRequest, ChatResponse
from ..knowledge.retrieval import retrieve_context
from ..chat.responder import generate_answer
from ..chat.conversation import add_to_memory, get_memory_context
from ..auth.dependencies import get_current_user, get_db
from ..utils.logging_config import logger

router = APIRouter(prefix="/chat", tags=["Chat"])
@router.post("/", response_model=ChatResponse)
async def chat_endpoint(
    request: ChatRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    session_id = request.session_id or f"user_{current_user.id}"
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    # 1. Retrieve relevant context from knowledge base (filter by current user)
    context_docs, metadatas, distances = retrieve_context(
        question, 
        user_id=str(current_user.id),   # <<< ADDED: pass user_id
        top_k=5
    )
    
    if not context_docs:
        answer = "I'm sorry, I cannot find the answer in the provided knowledge base. Please ask about something else."
        sources = []
    else:
        # 2. Get conversation memory for this session
        memory_context = get_memory_context(session_id)
        # 3. Generate answer (using local QA model)
        answer = generate_answer(question, context_docs, memory_context)
        sources = list(set([m.get("title", m.get("source", "Unknown")) for m in metadatas]))
    
    # 4. Store in memory
    add_to_memory(session_id, question, answer)
    logger.info(f"User {current_user.username} asked: {question[:100]}...")
    
    return ChatResponse(answer=answer, sources=sources, confidence=None)