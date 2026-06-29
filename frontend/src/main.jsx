import React, { useEffect, useMemo, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Bot,
  Brain,
  Building2,
  FileText,
  Loader2,
  RefreshCcw,
  Send,
  Sparkles,
  Upload,
  User,
} from "lucide-react";
import "./styles.css";

const API_BASE = "http://127.0.0.1:8000";

function App() {
  const [sessionId] = useState(() => `ksum-${crypto.randomUUID()}`);
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Welcome. I can help founders navigate Kerala Startup Mission programs, incubation, funding readiness, mentorship, and ecosystem resources. Upload knowledge documents for grounded answers.",
      sources: [],
    },
  ]);
  const [input, setInput] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [health, setHealth] = useState(null);
  const [documents, setDocuments] = useState([]);
  const chatEndRef = useRef(null);

  useEffect(() => {
    refreshStatus();
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const canSend = useMemo(() => input.trim().length > 0 && !isSending, [input, isSending]);

  async function refreshStatus() {
    try {
      const [healthResponse, documentsResponse] = await Promise.all([
        fetch(`${API_BASE}/health`),
        fetch(`${API_BASE}/documents`),
      ]);
      setHealth(await healthResponse.json());
      const documentData = await documentsResponse.json();
      setDocuments(documentData.documents || []);
    } catch {
      setHealth({ status: "offline", model: "llama3.2:3b", documents: 0, chunks: 0 });
      setDocuments([]);
    }
  }

  async function sendMessage(event) {
    event.preventDefault();
    if (!canSend) return;

    const userMessage = input.trim();
    setInput("");
    setIsSending(true);
    setMessages((current) => [...current, { role: "user", content: userMessage }]);

    try {
      const response = await fetch(`${API_BASE}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: userMessage, session_id: sessionId }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || "Unable to get a response.");
      }

      const data = await response.json();
      setMessages((current) => [
        ...current,
        { role: "assistant", content: data.answer, sources: data.sources || [] },
      ]);
    } catch (error) {
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: `Backend error: ${error.message}`,
          sources: [],
          error: true,
        },
      ]);
    } finally {
      setIsSending(false);
      refreshStatus();
    }
  }

  async function uploadDocument(event) {
    const file = event.target.files?.[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);
    setIsUploading(true);

    try {
      const response = await fetch(`${API_BASE}/documents/upload`, {
        method: "POST",
        body: formData,
      });
      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || "Upload failed.");
      }
      const data = await response.json();
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: `Knowledge updated with ${data.chunks_added} chunks from ${data.filename}.`,
          sources: [],
        },
      ]);
      refreshStatus();
    } catch (error) {
      setMessages((current) => [
        ...current,
        { role: "assistant", content: `Upload error: ${error.message}`, sources: [], error: true },
      ]);
    } finally {
      setIsUploading(false);
      event.target.value = "";
    }
  }

  async function clearMemory() {
    await fetch(`${API_BASE}/memory?session_id=${encodeURIComponent(sessionId)}`, {
      method: "DELETE",
    });
    setMessages([
      {
        role: "assistant",
        content: "Conversation memory cleared for this session.",
        sources: [],
      },
    ]);
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">
            <Building2 size={28} />
          </div>
          <div>
            <h1>Kerala Startup Mission</h1>
            <p>RAG Founder Assistant</p>
          </div>
        </div>

        <section className="status-panel">
          <div className="panel-title">
            <Brain size={18} />
            <span>System Status</span>
          </div>
          <dl>
            <div>
              <dt>Model</dt>
              <dd>{health?.model || "llama3.2:3b"}</dd>
            </div>
            <div>
              <dt>Backend</dt>
              <dd className={health?.status === "ok" ? "online" : "offline"}>
                {health?.status === "ok" ? "Online" : "Offline"}
              </dd>
            </div>
            <div>
              <dt>Documents</dt>
              <dd>{health?.documents ?? 0}</dd>
            </div>
            <div>
              <dt>Chunks</dt>
              <dd>{health?.chunks ?? 0}</dd>
            </div>
          </dl>
        </section>

        <section className="upload-panel">
          <div className="panel-title">
            <FileText size={18} />
            <span>Knowledge Base</span>
          </div>
          <label className="upload-button">
            {isUploading ? <Loader2 className="spin" size={18} /> : <Upload size={18} />}
            <span>{isUploading ? "Indexing" : "Upload Document"}</span>
            <input type="file" accept=".txt,.md,.pdf" onChange={uploadDocument} />
          </label>
          <div className="document-list">
            {documents.length === 0 ? (
              <p>No documents indexed yet.</p>
            ) : (
              documents.map((document) => <span key={document}>{document}</span>)
            )}
          </div>
        </section>

        <div className="sidebar-actions">
          <button type="button" onClick={refreshStatus}>
            <RefreshCcw size={18} />
            <span>Refresh</span>
          </button>
          <button type="button" onClick={clearMemory}>
            <Brain size={18} />
            <span>Clear Memory</span>
          </button>
        </div>
      </aside>

      <section className="chat-area">
        <header className="chat-header">
          <div>
            <p className="eyebrow">
              <Sparkles size={16} />
              Local AI + Retrieval + Memory
            </p>
            <h2>Startup ecosystem assistant</h2>
          </div>
          <div className="accent-strip">
            <span className="green" />
            <span className="blue" />
            <span className="orange" />
          </div>
        </header>

        <div className="messages" aria-live="polite">
          {messages.map((message, index) => (
            <article key={`${message.role}-${index}`} className={`message ${message.role}`}>
              <div className="avatar">
                {message.role === "assistant" ? <Bot size={19} /> : <User size={19} />}
              </div>
              <div className={`bubble ${message.error ? "error" : ""}`}>
                <p>{message.content}</p>
                {message.sources?.length > 0 && (
                  <div className="sources">
                    <strong>Sources</strong>
                    {message.sources.map((source, sourceIndex) => (
                      <div className="source" key={`${source.document}-${sourceIndex}`}>
                        <span>{source.document}</span>
                        <small>{source.preview}</small>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </article>
          ))}
          {isSending && (
            <article className="message assistant">
              <div className="avatar">
                <Bot size={19} />
              </div>
              <div className="bubble thinking">
                <Loader2 className="spin" size={18} />
                <span>Thinking with local context...</span>
              </div>
            </article>
          )}
          <div ref={chatEndRef} />
        </div>

        <form className="composer" onSubmit={sendMessage}>
          <input
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder="Ask about incubation, funding readiness, mentoring, events, or founder support..."
          />
          <button type="submit" disabled={!canSend}>
            {isSending ? <Loader2 className="spin" size={20} /> : <Send size={20} />}
          </button>
        </form>
      </section>
    </main>
  );
}

createRoot(document.getElementById("root")).render(<App />);
