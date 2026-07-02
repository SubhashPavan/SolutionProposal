from __future__ import annotations

import base64
from dataclasses import dataclass

import fitz  # PyMuPDF

from app.config import settings


@dataclass
class Page:
    index: int          # 0-based page index
    number: int         # 1-based page number for display
    png_b64: str        # rasterized page image
    text: str           # extracted text (may be sparse for design-heavy PDFs)


def rasterize_pdf(path: str) -> list[Page]:
    """Render every page to a PNG (base64) + pull whatever text is embedded.

    Uses PyMuPDF so no poppler / system deps are required.
    """
    doc = fitz.open(path)
    limit = settings.max_pages or doc.page_count
    pages: list[Page] = []
    for i in range(min(limit, doc.page_count)):
        page = doc[i]
        pix = page.get_pixmap(dpi=settings.pdf_dpi)
        png = pix.tobytes("png")
        pages.append(
            Page(
                index=i,
                number=i + 1,
                png_b64=base64.b64encode(png).decode(),
                text=(page.get_text() or "").strip(),
            )
        )
    doc.close()
    return pages
