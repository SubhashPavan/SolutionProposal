from __future__ import annotations

from dataclasses import dataclass, field

from app.config import settings
from app.llm import image_block, vision_json
from app.pdf_ingest import Page

SECTION_SYSTEM = """You segment a technical document into logical SECTIONS by looking at
consecutive page images. A section is a coherent topic/chapter/sub-topic that a reader
would ask one question about. A section OFTEN spans multiple pages — detect continuity:
if a page continues the topic of the previous page (no new heading, mid-figure, "cont."),
it belongs to the SAME section.

You are given the currently OPEN section (from the previous window, may be null) and the
page images of the CURRENT window (each labelled with its page number).

Return STRICT JSON:
{
  "sections": [
    {
      "title": "concise section title",
      "continues_open": true|false,   // true ONLY for the first section if it continues the OPEN section
      "pages": [<page numbers in this window that belong to this section>]
    }
  ]
}
Order sections by page. Assign EVERY window page to exactly one section. Return ONLY JSON.
"""


@dataclass
class Section:
    title: str
    pages: list[int] = field(default_factory=list)  # 0-based page indices


def sectionize(pages: list[Page]) -> list[Section]:
    """Group pages into logical sections using vision + continuity detection."""
    sections: list[Section] = []
    window = max(2, settings.section_window)
    by_number = {p.number: p.index for p in pages}

    i = 0
    while i < len(pages):
        chunk = pages[i : i + window]
        open_title = sections[-1].title if sections else None

        blocks: list[dict] = [{
            "type": "text",
            "text": (
                f"OPEN section: {open_title!r}\n"
                if open_title else "OPEN section: null\n"
            ) + "Current window pages follow (page number precedes each image):",
        }]
        for p in chunk:
            blocks.append({"type": "text", "text": f"Page {p.number}:"})
            blocks.append(image_block(p.png_b64))
        blocks.append({"type": "text", "text": "Segment these pages into sections."})

        try:
            data = vision_json(
                settings.vision_model, SECTION_SYSTEM, blocks,
                temperature=0.1, max_tokens=1500,
            )
            parsed = data.get("sections", []) or []
        except Exception:  # noqa: BLE001 - degrade: whole window is one section
            parsed = [{"title": open_title or f"Section p{chunk[0].number}",
                       "continues_open": bool(open_title),
                       "pages": [p.number for p in chunk]}]

        for si, sec in enumerate(parsed):
            nums = [n for n in sec.get("pages", []) if n in by_number]
            idxs = [by_number[n] for n in nums]
            if not idxs:
                continue
            if si == 0 and sec.get("continues_open") and sections:
                sections[-1].pages.extend(idxs)
            else:
                sections.append(Section(title=str(sec.get("title") or "Section").strip(),
                                        pages=idxs))
        i += window

    # De-dup / sort page indices within each section.
    for s in sections:
        s.pages = sorted(dict.fromkeys(s.pages))
    return [s for s in sections if s.pages]
