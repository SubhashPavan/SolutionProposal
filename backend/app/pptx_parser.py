from __future__ import annotations

from dataclasses import dataclass, field

from pptx import Presentation
from pptx.util import Emu


@dataclass
class ParsedSlide:
    index: int
    title: str
    bullets: list[str] = field(default_factory=list)
    tables: list[list[list[str]]] = field(default_factory=list)
    notes: str = ""
    image_count: int = 0

    def as_text(self) -> str:
        parts: list[str] = []
        if self.title:
            parts.append(f"TITLE: {self.title}")
        if self.bullets:
            parts.append("CONTENT:\n" + "\n".join(f"- {b}" for b in self.bullets))
        for t, table in enumerate(self.tables):
            rows = ["\t".join(cell for cell in row) for row in table]
            parts.append(f"TABLE {t + 1}:\n" + "\n".join(rows))
        if self.image_count:
            parts.append(f"[{self.image_count} image(s)/diagram(s) on this slide]")
        if self.notes:
            parts.append(f"SPEAKER NOTES: {self.notes}")
        return "\n\n".join(parts).strip()


def _shape_text(shape) -> str:
    if not shape.has_text_frame:
        return ""
    lines = []
    for para in shape.text_frame.paragraphs:
        text = "".join(run.text for run in para.runs).strip()
        if text:
            lines.append(text)
    return "\n".join(lines)


def parse_pptx(path: str) -> list[ParsedSlide]:
    """Extract text, bullets, tables and notes for every slide."""
    prs = Presentation(path)
    slides: list[ParsedSlide] = []

    for i, slide in enumerate(prs.slides):
        title = ""
        bullets: list[str] = []
        tables: list[list[list[str]]] = []
        image_count = 0

        # Prefer the layout's title placeholder.
        if slide.shapes.title is not None:
            title = (slide.shapes.title.text or "").strip()

        for shape in slide.shapes:
            if shape.shape_type == 13:  # PICTURE
                image_count += 1
                continue
            if shape.has_table:
                table = [
                    [cell.text.strip() for cell in row.cells]
                    for row in shape.table.rows
                ]
                tables.append(table)
                continue
            if shape == slide.shapes.title:
                continue
            text = _shape_text(shape)
            if not text:
                continue
            for line in text.split("\n"):
                line = line.strip()
                if line and line != title:
                    bullets.append(line)

        notes = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame is not None:
            notes = (slide.notes_slide.notes_text_frame.text or "").strip()

        if not title:
            title = bullets[0] if bullets else f"Slide {i + 1}"

        slides.append(
            ParsedSlide(
                index=i,
                title=title,
                bullets=bullets,
                tables=tables,
                notes=notes,
                image_count=image_count,
            )
        )

    return slides
