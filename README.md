# AI Knowledge Chatbot with RAG  

**A document‑aware chatbot that answers questions exclusively from your own knowledge base – PDFs, text files, and web pages.**  

---

## 📌 1. Overview  

**AI Knowledge Chatbot** is a full‑stack retrieval‑augmented generation (RAG) system that lets you upload your own documents and ask questions in natural language. The chatbot **never searches the internet** – it derives answers solely from the provided material, ensuring factual grounding and privacy.  

Built with a modular FastAPI backend, a lightweight ChromaDB vector store, and a modern glass‑morphic frontend, the system supports user authentication, per‑user document isolation, short‑term conversation memory, and seamless document management (add/delete without retraining). All AI models run locally – no API keys or external calls required.  

---

## 🚀 2. Features  

### ✅ Core Requirements  

- **Trainable on a custom knowledge base** – upload PDFs, .txt files, or add web pages by URL.  
- **Accurate answers from your documents only** – responses are extracted directly from retrieved text chunks.  
- **Graceful fallback** – if the answer is not found, the chatbot politely responds: *“I'm sorry, I cannot find the answer in the provided knowledge base.”*  

### ✨ Additional Features  

- **Intelligent retrieval** – semantic vector search using Sentence‑Transformers (all‑MiniLM‑L6‑v2) and ChromaDB.  
- **Conversation memory** – remembers the last 5 exchanges per session (via session ID).  
- **Multi‑format support** – PDF, plain text, and web pages.  
- **Incremental knowledge updates** – add or delete documents without retraining.  
- **User authentication** – JWT‑based registration/login with per‑user document isolation.  
- **Auto‑generated API documentation** – interactive Swagger UI at `/docs`.  
- **Backend logging** – both console and file logging for monitoring.  

---

## 🏗️ 3. System Architecture  

```
┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
│   Frontend      │      │    Backend      │      │   Databases     │
│  (HTML/CSS/JS)  │◄────►│   (FastAPI)     │◄────►│  SQLite (users, │
│                 │ HTTP │                 │      │   documents)    │
└─────────────────┘      └─────────────────┘      └─────────────────┘
                               │                           │
                               ▼                           ▼
                         ┌─────────────────┐      ┌─────────────────┐
                         │   RAG Pipeline  │      │   ChromaDB      │
                         │ (Ingestion /    │      │ (Vectors +      │
                         │  Retrieval / QA)│      │   chunks)       │
                         └─────────────────┘      └─────────────────┘
```

- **Frontend** – static files (HTML, CSS, JS) served on port 5500.  
- **Backend** – FastAPI application on port 8000, providing REST API endpoints.  
- **SQLite** – stores user accounts and document metadata (title, source, type, user_id).  
- **ChromaDB** – persists text chunks and their 384‑dim embeddings, with user_id filtering.  

---

## 🔧 4. Technology Stack  

| Component          | Technology                                                         |
|--------------------|--------------------------------------------------------------------|
| Backend Framework  | FastAPI (Python)                                                   |
| Frontend           | HTML5, CSS3, Vanilla JavaScript (no frameworks)                    |
| Relational DB      | SQLite (SQLAlchemy ORM)                                            |
| Vector DB          | ChromaDB (persistent, local)                                       |
| Embeddings         | Sentence‑Transformers – `all-MiniLM-L6-v2`                         |
| QA Model           | Hugging Face Transformers – `distilbert-base-cased-distilled-squad`|
| Authentication     | JWT (python-jose) + bcrypt                                         |
| PDF Extraction     | PyMuPDF (fitz)                                                     |
| Web Scraping       | `requests` + `BeautifulSoup` (with browser User‑Agent)             |
| Chunking           | Rule‑based sentence splitting (500 words, 50 overlap)              |
| Logging            | Python `logging` module (console + file)                           |
| API Docs           | Auto‑generated Swagger UI (`/docs`)                                |

All models and services run **locally** – no external API calls (no Gemini, no OpenAI).  

---

## 📂 5. Project Structure  

```
ai-knowledge-chatbot/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI entry point
│   │   ├── config.py               # Load .env variables
│   │   ├── models/
│   │   │   ├── database.py         # SQLAlchemy models (User, Document)
│   │   │   └── schemas.py          # Pydantic request/response models
│   │   ├── auth/
│   │   │   ├── auth_handler.py     # JWT creation/verification, password hashing
│   │   │   └── dependencies.py     # get_current_user, get_db
│   │   ├── knowledge/
│   │   │   ├── embedding.py        # SentenceTransformer wrapper
│   │   │   ├── vector_store.py     # ChromaDB wrapper with user filtering
│   │   │   ├── ingestion.py        # Text extraction, chunking, index storage
│   │   │   └── retrieval.py        # Vector search and chunk retrieval
│   │   ├── chat/
│   │   │   ├── responder.py        # QA pipeline (DistilBERT) for answer extraction
│   │   │   └── conversation.py     # In‑memory conversation memory (deque)
│   │   ├── routers/
│   │   │   ├── auth.py             # /auth/register, /auth/login
│   │   │   ├── chat.py             # /chat/ endpoint
│   │   │   └── admin.py            # /admin/upload-pdf, /admin/upload-text, /admin/webpage, /admin/documents, /admin/document/{id}
│   │   └── utils/
│   │       ├── logging_config.py   # Logger setup
│   │       └── exceptions.py       # Custom exceptions (if any)
│   ├── requirements.txt
│   ├── .env.example
│   └── data/                       # Auto‑created at runtime
│       ├── app.db                  # SQLite database
│       ├── chromadb/               # ChromaDB persistent store
│       └── uploads/                # Temporary uploaded files
├── frontend/
│   ├── index.html                  # Chat interface structure
│   ├── style.css                   # Glassmorphic design
│   └── script.js                   # All client logic (auth, chat, upload, docs)
├── .gitignore
└── README.md
```

---

## ⚙️ 6. Installation & Setup  

### 6.1 Prerequisites  

- Python 3.10+  
- pip (Python package manager)  

### 6.2 Clone the Repository  

```bash
git clone https://github.com/irfanhossain57/Ai-Knowledge-Chatbot.git
cd Ai-Knowledge-Chatbot
```

### 6.3 Backend Setup  

```bash
cd backend
python -m venv venv
source venv/bin/activate          # Linux/macOS
# or .\venv\Scripts\activate      # Windows
pip install -r requirements.txt
```

Create a `.env` file by copying `.env.example` and filling in the values:

```bash
cp .env.example .env
```

Edit `.env` (at minimum set `SECRET_KEY` – generate one with `python -c "import secrets; print(secrets.token_urlsafe(32))"`).  

Start the backend server:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 6.4 Frontend Setup  

In a **new terminal**:

```bash
cd frontend
python -m http.server 5500
```

Open your browser and navigate to `http://localhost:5500`.  

---

## 🧭 7. Usage Guide  

### 7.1 First Steps  

1. **Register** – click **Register**, enter a username and password.  
2. **Login** – click **Login** and provide the same credentials.  
3. After login, the upload buttons and document management become visible.  

### 7.2 Adding Documents  

- **PDF/TXT** – click **Upload PDF/TXT**, select a file. The title is auto‑set to the filename.  
- **Webpage** – click **Add Webpage**, enter the URL and a title (e.g., `https://en.wikipedia.org/wiki/Bangladesh`, `Wikipedia Bangladesh`).  

Wait for the success message showing the number of chunks indexed.  

### 7.3 Asking Questions  

Type a question in the input field and press **Send** or **Enter**.  
The chatbot will respond with an answer extracted from your documents. If the answer is not found, you'll see the fallback message.  

### 7.4 Managing Documents  

Click **Manage Documents** in the sidebar to see a list of all your uploaded files. Each entry has a **Delete** button – use it to remove a document from the knowledge base instantly.  

### 7.5 Conversation Memory  

The chatbot remembers the last 5 exchanges per session (the session ID is stored in `localStorage`). This allows follow‑up questions like *“And what about its population?”* after asking about a capital.  

### 7.6 Logout  

Click **Logout** – the JWT token is cleared and upload options are hidden.  

---

## 🔌 8. API Documentation  

The backend automatically provides interactive API documentation at:  

**Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)  

### 8.1 Endpoints Overview  

| Method | Endpoint                    | Description                                 | Auth Required |
|--------|-----------------------------|---------------------------------------------|---------------|
| POST   | `/auth/register`            | Register a new user                         | ❌ No         |
| POST   | `/auth/login`               | Login and receive JWT token                 | ❌ No         |
| POST   | `/chat/`                    | Ask a question                              | ✅ Yes        |
| POST   | `/admin/upload-pdf`         | Upload a PDF file                           | ✅ Yes        |
| POST   | `/admin/upload-text`        | Upload a .txt file                          | ✅ Yes        |
| POST   | `/admin/webpage`            | Add a webpage by URL                        | ✅ Yes        |
| GET    | `/admin/documents`          | List user's documents                       | ✅ Yes        |
| DELETE | `/admin/document/{doc_id}`  | Delete a document and its chunks            | ✅ Yes        |

All endpoints require a valid JWT token in the `Authorization: Bearer <token>` header, except the auth endpoints.  

---

## 🧪 9. Performance & Analysis  

- **First query latency**: ~5‑10 seconds (due to loading the QA model into memory).  
- **Subsequent queries**: 200–800 ms (embedding, ChromaDB query, QA inference).  
- **Document ingestion**: depends on file size – a typical 5‑page PDF ingests in ~1‑2 seconds.  
- **Lighthouse scores** (local build):  
  - **LCP**: 0.72 s (good)  
  - **CLS**: 0.00 (good)  
  - **INP**: 24 ms (good)  
- **Frontend bundle size**: < 50 KB (no external libraries).  

All models run on CPU; for faster inference, you can enable GPU support by setting `device=0` in the QA pipeline (requires PyTorch with CUDA).  

---

## 🤝 10. Individual Contribution  

This project was developed by **Md. Irfan Hossain** (Student ID: 24341069) as part of a university assignment / personal project. All modules – backend (FastAPI, ChromaDB, QA model, JWT, ingestion), frontend (HTML/CSS/JS), and integration – were built from scratch.  

---

## 🔗 11. References & Acknowledgments  

- **FastAPI** – [https://fastapi.tiangolo.com/](https://fastapi.tiangolo.com/)  
- **ChromaDB** – [https://docs.trychroma.com/](https://docs.trychroma.com/)  
- **Sentence‑Transformers** – [https://www.sbert.net/](https://www.sbert.net/)  
- **Hugging Face Transformers** – [https://huggingface.co/docs/transformers](https://huggingface.co/docs/transformers)  
- **DistilBERT QA model** – [distilbert-base-cased-distilled-squad](https://huggingface.co/distilbert-base-cased-distilled-squad)  
- **PyMuPDF** – [https://pymupdf.readthedocs.io/](https://pymupdf.readthedocs.io/)  
- **BeautifulSoup** – [https://www.crummy.com/software/BeautifulSoup/](https://www.crummy.com/software/BeautifulSoup/)  
- **SQLAlchemy** – [https://www.sqlalchemy.org/](https://www.sqlalchemy.org/)  

---

## 📝 12. License  

This project is open‑source and available under the **MIT License**.  

---

⭐ *If you find this project useful, please give it a star on GitHub!*  

**Happy asking!** 🚀
