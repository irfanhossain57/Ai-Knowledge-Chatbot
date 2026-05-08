# AI Knowledge Chatbot

A RAG‑based chatbot that answers questions **only** from your uploaded documents (PDF, text, webpages). Built with FastAPI, ChromaDB, sentence‑transformers, and a local Hugging Face QA model.

## Features

- ✅ Train on custom knowledge base (PDF, TXT, webpage)
- ✅ Accurate answers only from your documents
- ✅ Graceful fallback for out‑of‑scope questions
- ✅ Intelligent retrieval (vector search)
- ✅ Conversation memory (per session)
- ✅ User authentication (JWT) + admin role
- ✅ Modern chat UI with dark/light glassmorphic design
- ✅ Document management (add/delete from UI)
- ✅ Self‑contained – no external API keys required

## Tech Stack

- **Backend**: FastAPI, SQLite, ChromaDB, sentence‑transformers, transformers (distilbert)
- **Frontend**: HTML/CSS/JS (vanilla), Fetch API
- **Authentication**: JWT with bcrypt

## Quick Start

1. Clone the repo
2. Set up virtual environment, install dependencies (see `backend/requirements.txt`)
3. Run backend: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload`
4. Run frontend: `cd frontend && python -m http.server 5500`
5. Open `http://localhost:5500`, register, login, upload documents, ask questions.

## License

MIT