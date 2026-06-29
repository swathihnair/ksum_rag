# Kerala Startup Mission RAG Chatbot

A professional full-stack RAG chatbot for Kerala Startup Mission using:

- Python FastAPI backend
- Ollama `llama3.2:3b`
- Local persistent memory with SQLite
- Local document retrieval with TF-IDF embeddings
- React + Vite frontend
- Green, blue, and orange KSUM-inspired theme

## Prerequisites

1. Install Ollama from https://ollama.com
2. Pull the model:

```powershell
ollama pull llama3.2:3b
```

3. Keep Ollama running:

```powershell
ollama serve
```

## Backend Setup

```powershell
cd D:\ksum-rag-chatbot\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python seed_knowledge.py
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

If `python` is not recognized, install Python 3.11+ from https://www.python.org/downloads/ and enable "Add python.exe to PATH" during installation.

## Frontend Setup

```powershell
cd D:\ksum-rag-chatbot\frontend
npm install
npm run dev
```

Open the local URL shown by Vite, usually:

```text
http://localhost:5173
```

## How RAG Works

1. **Dynamic Web Scraping**: Each chat request fetches live content directly from https://startupmission.kerala.gov.in/ in real-time
2. Upload additional `.txt`, `.md`, or `.pdf` knowledge files from the frontend for supplementary information
3. The backend combines live website content with local document chunks for comprehensive answers
4. Each chat request retrieves the most relevant information from both sources
5. The chatbot sends the retrieved context, recent memory, and user question to Ollama
6. Conversations are saved in SQLite for persistent memory

**Key Feature**: Answers are dynamically fetched from the official KSUM website, ensuring up-to-date information!

## API Endpoints

- `GET /health`
- `POST /chat`
- `POST /documents/upload`
- `GET /documents`
- `GET /memory`
- `DELETE /memory`

## Notes

- The system prompt is tuned for Kerala Startup Mission startup, incubation, innovation, funding, mentoring, and ecosystem support conversations.
- The app works locally and does not require a paid API key.
- For production, add authentication, admin upload controls, encrypted memory storage, and a stronger vector database.
