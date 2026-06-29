from __future__ import annotations

from pathlib import Path
from typing import List

import httpx
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from memory import MemoryStore
from rag import KnowledgeBase
from web_scraper import WebScraper


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = BASE_DIR / "uploads"
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL_NAME = "llama3.2:3b"

DATA_DIR.mkdir(exist_ok=True)
UPLOAD_DIR.mkdir(exist_ok=True)

app = FastAPI(
    title="Kerala Startup Mission RAG Chatbot",
    description="Local RAG chatbot powered by Ollama llama3.2:3b",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

memory = MemoryStore(DATA_DIR / "memory.sqlite")
knowledge = KnowledgeBase(DATA_DIR / "knowledge.json")
web_scraper = WebScraper()


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    session_id: str = Field(default="default", min_length=1)


class Source(BaseModel):
    document: str
    preview: str
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: List[Source]
    session_id: str


def build_prompt(message: str, retrieved_context: str, recent_memory: str) -> str:
    return f"""
You are the official-style AI assistant for Kerala Startup Mission (KSUM).
Your tone is professional, concise, founder-friendly, and action-oriented.

You help with startup incubation, ideation, funding readiness, mentorship,
technology commercialization, founder resources, events, programs, and ecosystem navigation.

IMPORTANT: You have access to LIVE content directly from the Kerala Startup Mission website (https://startupmission.kerala.gov.in/).
Use this live information to provide the most accurate and up-to-date answers.

When answering, prioritize the live website content over the local knowledge base.
If specific details like deadlines, application links, or contact information are not in the context,
recommend visiting the official KSUM website or contacting Kerala Startup Mission directly.

Recent conversation memory:
{recent_memory or "No previous conversation memory."}

Retrieved knowledge context (including live website data):
{retrieved_context or "No retrieved context available."}

User question:
{message}

Answer:
""".strip()


async def ask_ollama(prompt: str) -> str:
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.35,
            "top_p": 0.9,
            "num_ctx": 4096,
        },
    }

    try:
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(OLLAMA_URL, json=payload)
            response.raise_for_status()
    except httpx.ConnectError as exc:
        raise HTTPException(
            status_code=503,
            detail="Ollama is not running. Start it with `ollama serve` and pull `llama3.2:3b`.",
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"Ollama error: {exc.response.text}") from exc

    data = response.json()
    return data.get("response", "").strip() or "I could not generate a response."


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "model": MODEL_NAME,
        "documents": knowledge.document_count(),
        "chunks": knowledge.chunk_count(),
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    # Fetch live content from KSUM website
    live_content = await web_scraper.search_ksum_website(request.message)
    
    # Also search local knowledge base
    matches = knowledge.search(request.message, top_k=3)
    local_context = "\n\n".join(
        f"Document: {item['document']}\nContent: {item['text']}" for item in matches
    )
    
    # Combine live and local content
    retrieved_context = f"LIVE CONTENT FROM KSUM WEBSITE:\n{live_content}\n\n"
    if local_context:
        retrieved_context += f"LOCAL KNOWLEDGE BASE:\n{local_context}"
    
    recent_memory = memory.format_recent_messages(request.session_id, limit=8)
    prompt = build_prompt(request.message, retrieved_context, recent_memory)

    memory.add_message(request.session_id, "user", request.message)
    answer = await ask_ollama(prompt)
    memory.add_message(request.session_id, "assistant", answer)

    # Add website as a source
    sources = [
        Source(
            document="startupmission.kerala.gov.in (Live)",
            preview=live_content[:240],
            score=1.0,
        )
    ]
    
    # Add local sources
    sources.extend([
        Source(
            document=item["document"],
            preview=item["text"][:240],
            score=round(float(item["score"]), 4),
        )
        for item in matches
    ])

    return ChatResponse(
        answer=answer,
        sources=sources,
        session_id=request.session_id,
    )


@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)) -> dict:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing file name.")

    suffix = Path(file.filename).suffix.lower()
    if suffix not in {".txt", ".md", ".pdf"}:
        raise HTTPException(status_code=400, detail="Upload .txt, .md, or .pdf files only.")

    safe_name = Path(file.filename).name
    destination = UPLOAD_DIR / safe_name
    content = await file.read()
    destination.write_bytes(content)

    added_chunks = knowledge.add_file(destination)
    return {
        "filename": safe_name,
        "chunks_added": added_chunks,
        "total_documents": knowledge.document_count(),
        "total_chunks": knowledge.chunk_count(),
    }


@app.get("/documents")
def list_documents() -> dict:
    return {
        "documents": knowledge.list_documents(),
        "chunks": knowledge.chunk_count(),
    }


@app.get("/memory")
def get_memory(session_id: str = "default") -> dict:
    return {"session_id": session_id, "messages": memory.get_recent_messages(session_id, limit=50)}


@app.delete("/memory")
def clear_memory(session_id: str = "default") -> dict:
    deleted = memory.clear_session(session_id)
    return {"session_id": session_id, "deleted_messages": deleted}
