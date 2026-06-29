from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class KnowledgeBase:
    def __init__(self, store_path: Path) -> None:
        self.store_path = store_path
        self.store_path.parent.mkdir(parents=True, exist_ok=True)
        self.chunks: List[Dict[str, str]] = []
        self._vectorizer: TfidfVectorizer | None = None
        self._matrix = None
        self._load()

    def _load(self) -> None:
        if self.store_path.exists():
            self.chunks = json.loads(self.store_path.read_text(encoding="utf-8"))
        self._rebuild_index()

    def _save(self) -> None:
        self.store_path.write_text(json.dumps(self.chunks, indent=2), encoding="utf-8")

    def _rebuild_index(self) -> None:
        if not self.chunks:
            self._vectorizer = None
            self._matrix = None
            return

        self._vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self._matrix = self._vectorizer.fit_transform([chunk["text"] for chunk in self.chunks])

    def add_file(self, file_path: Path) -> int:
        text = extract_text(file_path)
        chunks = chunk_text(text)
        existing_ids = {chunk["id"] for chunk in self.chunks}
        new_chunks = []

        for index, chunk in enumerate(chunks):
            chunk_id = f"{file_path.name}:{index}"
            if chunk_id in existing_ids:
                continue
            new_chunks.append(
                {
                    "id": chunk_id,
                    "document": file_path.name,
                    "text": chunk,
                }
            )

        self.chunks.extend(new_chunks)
        self._save()
        self._rebuild_index()
        return len(new_chunks)

    def search(self, query: str, top_k: int = 4) -> List[Dict[str, str | float]]:
        if not self.chunks or self._vectorizer is None or self._matrix is None:
            return []

        query_vector = self._vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self._matrix).flatten()
        ranked = scores.argsort()[::-1][:top_k]

        results = []
        for index in ranked:
            score = float(scores[index])
            if score <= 0:
                continue
            item = dict(self.chunks[int(index)])
            item["score"] = score
            results.append(item)
        return results

    def list_documents(self) -> List[str]:
        return sorted({chunk["document"] for chunk in self.chunks})

    def document_count(self) -> int:
        return len(self.list_documents())

    def chunk_count(self) -> int:
        return len(self.chunks)


def extract_text(file_path: Path) -> str:
    suffix = file_path.suffix.lower()
    if suffix in {".txt", ".md"}:
        return file_path.read_text(encoding="utf-8", errors="ignore")

    if suffix == ".pdf":
        reader = PdfReader(str(file_path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    raise ValueError(f"Unsupported file type: {suffix}")


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 160) -> List[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []

    chunks = []
    start = 0
    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))
        chunks.append(cleaned[start:end])
        if end == len(cleaned):
            break
        start = max(0, end - overlap)
    return chunks
