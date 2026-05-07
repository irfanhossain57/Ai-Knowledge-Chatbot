from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth, chat, admin
from .utils.logging_config import logger

app = FastAPI(title="AI Knowledge Chatbot API", version="1.0.0")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # in production, restrict to frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(admin.router)

@app.on_event("startup")
def startup():
    logger.info("Starting Chatbot Backend...")

@app.get("/")
def root():
    return {"message": "AI Knowledge Chatbot API is running. Visit /docs for documentation."}