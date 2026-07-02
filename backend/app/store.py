from __future__ import annotations

import threading
from dataclasses import asdict, dataclass, field

from app.index_store import VisualIndex


@dataclass
class Visual:
    id: int
    title: str
    svg: str
    summary: str
    questions: list[str] = field(default_factory=list)
    section_title: str = ""
    pages: list[int] = field(default_factory=list)

    def public(self) -> dict:
        d = asdict(self)
        return d


@dataclass
class DocState:
    state: str = "idle"  # idle | processing | ready | error
    filename: str = ""
    message: str = ""
    total: int = 0        # total pages
    processed: int = 0    # pages processed
    visuals: list[Visual] = field(default_factory=list)

    def status(self) -> dict:
        return {
            "state": self.state,
            "filename": self.filename,
            "message": self.message,
            "total": self.total,
            "processed": self.processed,
            "visuals": len(self.visuals),
            "progress": round(self.processed / self.total, 3) if self.total else 0.0,
        }


class Store:
    """Single active document held in memory."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.doc = DocState()
        self.index = VisualIndex()

    def reset(self, filename: str, total: int) -> None:
        with self._lock:
            self.doc = DocState(state="processing", filename=filename, total=total,
                                message="Reading document…")
            self.index = VisualIndex()

    def set_total(self, total: int) -> None:
        with self._lock:
            self.doc.total = total

    def set_message(self, message: str) -> None:
        with self._lock:
            self.doc.message = message

    def set_progress(self, processed: int, message: str | None = None) -> None:
        with self._lock:
            self.doc.processed = processed
            if message:
                self.doc.message = message

    def add_visual(self, v: Visual) -> None:
        with self._lock:
            self.doc.visuals.append(v)

    def next_visual_id(self) -> int:
        with self._lock:
            return len(self.doc.visuals)

    def finish(self) -> None:
        # Build the retrieval index over everything generated.
        visuals = self.visuals()
        self.index.build(visuals)
        with self._lock:
            self.doc.state = "ready"
            self.doc.message = "Live"

    def fail(self, message: str) -> None:
        with self._lock:
            self.doc.state = "error"
            self.doc.message = message

    def status(self) -> dict:
        with self._lock:
            return self.doc.status()

    def get_document(self) -> dict:
        with self._lock:
            return {
                "filename": self.doc.filename,
                "state": self.doc.state,
                "visuals": [v.public() for v in self.doc.visuals],
            }

    def visuals(self) -> list[Visual]:
        with self._lock:
            return list(self.doc.visuals)

    def query(self, text: str, max_visuals: int = 3, threshold: float = 0.28) -> dict:
        """Retrieve the visual(s) that best answer a spoken question."""
        from app.router_llm import compose_answer

        visuals = self.visuals()
        if not visuals:
            return {"visual_ids": [], "narration": "No document is loaded yet.", "matches": []}

        ranked = self.index.search(text, k=15)
        picked = [(vid, sc) for vid, sc in ranked if sc >= threshold][:max_visuals]
        if not picked and ranked:
            picked = ranked[:1]  # always answer with the closest

        by_id = {v.id: v for v in visuals}
        chosen = [by_id[vid] for vid, _ in picked if vid in by_id]
        narration = compose_answer(text, chosen)
        return {
            "visual_ids": [v.id for v in chosen],
            "narration": narration,
            "matches": [{"id": vid, "score": round(sc, 3)} for vid, sc in picked],
        }


store = Store()
