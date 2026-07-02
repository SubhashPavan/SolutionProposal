from __future__ import annotations

import re

from app.config import settings
from app.llm import image_block, vision_json

# ---------------------------------------------------------------------------
# Visual language — modelled on the Infosys GenAI "Agentic Operations" studio:
# near-black canvas, faint blueprint grid, and a flow of accent-coloured glass
# cards (icon chip + uppercase category label + title + subtitle) linked by
# dashed arrows. Multi-accent, cinematic, premium.
# ---------------------------------------------------------------------------
VISUAL_SYSTEM = """You are the lead information designer for the Infosys GenAI Business
Studio. You convert a section of a technical proposal / whitepaper into ONE or a FEW
premium, dark-mode SVG visuals in the studio's signature "agentic flow" style.

DISTIL, don't transcribe. Each visual answers a specific question a client might ask.
A senior exec must grasp it in ~5 seconds.

THE STUDIO VISUAL LANGUAGE (match this exactly):
- Canvas: full 1280x720 rect fill #030712 (near-black, blue-tinted). Over it, a faint
  blueprint GRID (thin lines rgba(255,255,255,0.035), ~48px cells) and 1-2 large soft
  radial glows (accent colors at ~0.14 opacity) for depth.
- NODES are GLASS CARDS: fill rgba(255,255,255,0.025), 1px border in the card's ACCENT
  at ~40% opacity, rounded rx 18-22, a soft accent glow. Inside each card, top-to-bottom:
    * an ICON CHIP: rounded square ~46px, fill = accent at 12% opacity, 1px accent border,
      containing a crisp minimal icon (1.75px stroke, rounded caps) in the accent color.
    * an optional UPPERCASE category label (11px, accent color, letter-spacing 1.5).
    * a bold TITLE (19-22px, #F8FAFC).
    * a muted SUBTITLE (13-14px, #94A3B8), <= 6 words.
- MULTI-ACCENT: give different nodes different accents from this set (Tailwind hues):
    violet #8B5CF6 (icon #A78BFA), teal #2DD4BF (#5EEAD4), emerald #10B981 (#34D399),
    rose #F43F5E (#FB7185), amber #F59E0B (#FBBF24), blue #3B82F6 (#60A5FA), cyan #22D3EE.
- CONNECTORS: dashed lines stroke rgba(148,163,184,0.45) stroke-dasharray "6 6", with a
  defined arrowhead marker in the same grey. Flows go left→right and may BRANCH.
- TITLE of the visual: heavy 40-46px #F8FAFC top-left; you MAY gradient one key phrase
  (define a linearGradient #60A5FA -> #FBBF24). Optional small pill badge (dark, accent
  border + accent text) above it.
- Fonts: font-family="Inter, Segoe UI, system-ui, sans-serif". Never below 12px.
- Generous even spacing (multiples of 8); >= 56px outer margins; nothing touches edges.

ARCHETYPES (pick what fits each visual): left→right process flow, branching flow,
layered architecture stack, hub-and-spoke, phased roadmap/timeline, KPI stat cards,
2x2 quadrant, comparison. Prefer the connected-card FLOW whenever content is a
process/pipeline/architecture — that is the house style.

SVG RULES:
- Root EXACTLY: <svg viewBox="0 0 1280 720" xmlns="http://www.w3.org/2000/svg"> ... </svg>
- Fully self-contained: inline shapes/text/defs only. NO <image>, external fonts, scripts, hrefs.
- Escape text: use &amp; for ampersands. Valid XML only.

You are given the page image(s) of ONE section. Return STRICT JSON:
{
  "summary": "2-3 sentence factual summary of what this section covers (for retrieval)",
  "svgs": [
    {
      "title": "short visual title (<= 8 words)",
      "svg": "the full self-contained <svg>...</svg>",
      "questions": ["4-8 natural-language questions a client could ask that THIS visual answers"]
    }
  ]
}
Produce 1 visual for a focused section, 2-3 if the section clearly covers distinct
sub-topics that would be asked about separately. Return ONLY the JSON object.
"""


def generate_section_visuals(section_title: str, page_images_b64: list[str]) -> dict:
    """Vision call: turn a section's page image(s) into 1-3 studio-style SVGs.

    Returns {"summary": str, "svgs": [{"title","svg","questions"[]}]}.
    """
    blocks: list[dict] = [
        {"type": "text", "text": f'SECTION: "{section_title}". Page image(s) follow:'}
    ]
    for b64 in page_images_b64[:8]:  # cap images per call
        blocks.append(image_block(b64))
    blocks.append({
        "type": "text",
        "text": "Design the studio visuals for this section as specified.",
    })

    try:
        data = vision_json(
            settings.generator_model, VISUAL_SYSTEM, blocks,
            temperature=0.5, max_tokens=14000,
        )
    except Exception as exc:  # noqa: BLE001
        return {"summary": section_title, "svgs": [
            {"title": section_title, "svg": _fallback_svg(section_title),
             "questions": [section_title], "error": str(exc)}
        ]}

    svgs = []
    for item in data.get("svgs", []) or []:
        svg = _sanitize_svg(item.get("svg", ""))
        if "<svg" not in svg.lower():
            svg = _fallback_svg(item.get("title") or section_title)
        svgs.append({
            "title": (item.get("title") or section_title).strip(),
            "svg": svg,
            "questions": [str(q).strip() for q in (item.get("questions") or []) if str(q).strip()],
        })
    if not svgs:
        svgs = [{"title": section_title, "svg": _fallback_svg(section_title),
                 "questions": [section_title]}]
    return {"summary": (data.get("summary") or section_title).strip(), "svgs": svgs}


# --- SVG hygiene ------------------------------------------------------------

_VALID_ENTITY = re.compile(r"&(?:#\d+|#x[0-9a-fA-F]+|[a-zA-Z][a-zA-Z0-9]*);")


def _sanitize_svg(raw: str) -> str:
    """Extract the <svg>…</svg> and repair the malformed XML models often emit."""
    match = re.search(r"<svg.*?</svg>", raw, re.DOTALL | re.IGNORECASE)
    svg = match.group(0).strip() if match else raw.strip()
    # Escape stray ampersands that are not part of a valid XML entity.
    out, i = [], 0
    for m in re.finditer(r"&", svg):
        start = m.start()
        out.append(svg[i:start])
        if _VALID_ENTITY.match(svg, start):
            out.append("&")
        else:
            out.append("&amp;")
        i = start + 1
    out.append(svg[i:])
    svg = "".join(out)
    # Strip control chars that break XML parsers.
    svg = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", svg)
    return svg


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _fallback_svg(title: str) -> str:
    return f"""<svg viewBox="0 0 1280 720" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="fg" cx="18%" cy="0%" r="80%">
      <stop offset="0%" stop-color="#3B82F6" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#030712" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="fb" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#60A5FA"/><stop offset="100%" stop-color="#FBBF24"/>
    </linearGradient>
  </defs>
  <rect width="1280" height="720" fill="#030712"/>
  <rect width="1280" height="720" fill="url(#fg)"/>
  <rect x="72" y="300" width="120" height="6" rx="3" fill="url(#fb)"/>
  <text x="72" y="380" font-size="44" fill="#F8FAFC" font-weight="800"
        font-family="Inter, Segoe UI, sans-serif">{_esc(title[:48])}</text>
</svg>"""
