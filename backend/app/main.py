from __future__ import annotations

import os
import tempfile

from fastapi import BackgroundTasks, FastAPI, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.config import settings
from app.generator import generate_section_visuals
from app.pdf_ingest import rasterize_pdf
from app.sectionizer import sectionize
from app.speech import issue_speech_token
from app.store import Visual, store

app = FastAPI(title="Solution Navigator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryIn(BaseModel):
    text: str


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "llm_ready": settings.llm_ready, "speech_ready": settings.speech_ready}


def _process(path: str, filename: str) -> None:
    """Background job: rasterize → sectionize (vision) → generate studio visuals → index."""
    try:
        store.set_message("Rendering pages…")
        pages = rasterize_pdf(path)
        store.set_total(len(pages))
        if not pages:
            store.fail("No pages found in the document.")
            return

        store.set_message("Analysing sections…")
        sections = sectionize(pages)
        if not sections:
            store.fail("Could not read any sections.")
            return

        by_index = {p.index: p for p in pages}
        done_pages = 0
        for s_i, section in enumerate(sections):
            store.set_progress(
                done_pages,
                f"Designing visuals · section {s_i + 1}/{len(sections)}: {section.title[:48]}",
            )
            imgs = [by_index[idx].png_b64 for idx in section.pages if idx in by_index]
            result = generate_section_visuals(section.title, imgs)
            for item in result["svgs"]:
                store.add_visual(Visual(
                    id=store.next_visual_id(),
                    title=item["title"],
                    svg=item["svg"],
                    summary=result["summary"],
                    questions=item["questions"],
                    section_title=section.title,
                    pages=[by_index[idx].number for idx in section.pages if idx in by_index],
                ))
            done_pages += len(section.pages)
            store.set_progress(min(done_pages, len(pages)))

        store.set_message("Building retrieval index…")
        store.finish()
    except Exception as exc:  # noqa: BLE001
        store.fail(f"Processing failed: {exc}")
    finally:
        try:
            os.remove(path)
        except OSError:
            pass


@app.post("/api/upload")
async def upload(background: BackgroundTasks, file: UploadFile) -> dict:
    name = file.filename or "document.pdf"
    if not name.lower().endswith(".pdf"):
        raise HTTPException(400, "Please upload a .pdf file")

    fd, tmp = tempfile.mkstemp(suffix=".pdf")
    with os.fdopen(fd, "wb") as f:
        f.write(await file.read())

    store.reset(name, total=0)
    background.add_task(_process, tmp, name)
    return {"ok": True, "filename": name}


@app.get("/api/status")
def status() -> dict:
    return store.status()


@app.get("/api/document")
def document() -> dict:
    return store.get_document()


@app.post("/api/query")
def query(body: QueryIn) -> dict:
    text = (body.text or "").strip()
    if not text:
        raise HTTPException(400, "Empty query")
    return {"query": text, **store.query(text)}


@app.get("/api/speech/token")
async def speech_token() -> dict:
    return await issue_speech_token()
