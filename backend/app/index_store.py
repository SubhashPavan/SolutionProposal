from __future__ import annotations

import threading

import faiss
import numpy as np

from app.config import settings

_embedder = None
_embedder_lock = threading.Lock()


def _embed_model():
    global _embedder
    if _embedder is None:
        with _embedder_lock:
            if _embedder is None:
                from sentence_transformers import SentenceTransformer

                _embedder = SentenceTransformer(settings.embed_model)
    return _embedder


def embed(texts: list[str]) -> np.ndarray:
    vecs = _embed_model().encode(
        texts, normalize_embeddings=True, show_progress_bar=False
    )
    return np.asarray(vecs, dtype="float32")


class VisualIndex:
    """FAISS index mapping anticipated questions -> the visual that answers them."""

    def __init__(self) -> None:
        self._index: faiss.Index | None = None
        self._owner: list[int] = []  # per-vector -> visual id

    def build(self, visuals: list) -> None:
        """visuals: list of store.Visual (each with .id, .title, .summary, .questions)."""
        texts: list[str] = []
        owner: list[int] = []
        for v in visuals:
            entries = list(v.questions) + [v.title, v.summary]
            for t in entries:
                if t and t.strip():
                    texts.append(t.strip())
                    owner.append(v.id)
        if not texts:
            self._index, self._owner = None, []
            return
        mat = embed(texts)
        index = faiss.IndexFlatIP(mat.shape[1])
        index.add(mat)
        self._index, self._owner = index, owner

    def search(self, query: str, k: int = 12) -> list[tuple[int, float]]:
        """Return [(visual_id, score)] ranked, de-duplicated to best score per visual."""
        if self._index is None:
            return []
        qv = embed([query])
        scores, idxs = self._index.search(qv, min(k, len(self._owner)))
        best: dict[int, float] = {}
        for score, i in zip(scores[0], idxs[0]):
            if i < 0:
                continue
            vid = self._owner[i]
            if vid not in best or score > best[vid]:
                best[vid] = float(score)
        return sorted(best.items(), key=lambda x: x[1], reverse=True)
