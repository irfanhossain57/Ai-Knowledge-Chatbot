# AI Knowledge Chatbot with Gemini Flash

Full‑stack chatbot that answers questions **only** from a custom knowledge base (PDF, text files, web pages). Built with FastAPI (backend) + vanilla JS frontend + ChromaDB + Gemini 1.5 Flash.

## Features
- ✅ Trainable on any document collection (incremental updates)
- ✅ Answers strictly from knowledge base (graceful fallback)
- ✅ Intelligent retrieval (vector search, context‑aware)
- ✅ Short‑term conversation memory (per session)
- ✅ Supports PDF, .txt, web page ingestion
- ✅ Authentication (JWT, user/admin roles)
- ✅ Admin endpoints to manage knowledge base
- ✅ Automatic API docs (Swagger)
- ✅ Logging for backend

## Tech Stack
- **Backend**: FastAPI, ChromaDB, sentence‑transformers, Gemini Flash API
- **Frontend**: HTML/CSS/JS (no framework)
- **Vector Embeddings**: all‑MiniLM‑L6‑v2 (local)

## Setup

### 1. Clone & environment
```bash
git clone <repo>
cd project/backend
python -m venv venv
source venv/bin/activate  # or .\venv\Scripts\activate on Windows
pip install -r requirements.txt