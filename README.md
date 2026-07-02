# Solution Navigator

An intelligent, voice-driven presentation app. Upload a solution-proposal **PDF** and
Claude reads it **page by page (vision)**, detects where sections break or continue,
and rebuilds the content as premium, on-brand **SVG visuals** in the Infosys GenAI
"agentic" studio style. When it goes **Live**, the presenter simply **speaks** — the
matching visual appears and narrates itself, and related views play one after another.

## How it works

```
PDF ─▶ rasterize pages (PyMuPDF, no poppler)
    ─▶ vision sectionizer   (Claude reads pages in windows, groups sections by continuity)
    ─▶ generator            (Claude vision → 1-3 studio SVGs per section
                             + a summary + the questions each visual answers)
    ─▶ embed questions      (sentence-transformers MiniLM) ─▶ FAISS index

Voice ─▶ ASR ─▶ embed query ─▶ FAISS retrieve top visual(s)
      ─▶ narration (Claude) ─▶ TTS, show visuals one after another
```

- **LLM:** Claude via Azure AI Foundry (Anthropic-native endpoint).
  - `VISION_MODEL` / `GENERATOR_MODEL` (default `claude-sonnet-4-5`) — reads pages, designs SVGs.
  - `ROUTER_MODEL` (`claude-haiku-4-5`) — composes the spoken answer.
  - *Opus is a one-line swap once it's deployed on the Foundry endpoint.*
- **Retrieval:** local MiniLM embeddings + FAISS (no external vector DB).
- **Voice:** Azure Speech when `SPEECH_KEY`/`SPEECH_REGION` are set; otherwise the browser
  Web Speech API (Chrome/Edge).
- **Theme:** Infosys GenAI agentic — near-black `#030712`, blueprint grid, multi-accent
  glass cards linked by dashed flows.

## Run

### Backend (FastAPI · port 8000)
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env      # fill in your Foundry key + endpoint
python -m uvicorn app.main:app --reload --port 8000
```

`.env` keys:
```
ANTHROPIC_FOUNDRY_KEY=...
ANTHROPIC_FOUNDRY_URL=https://<resource>.services.ai.azure.com/anthropic/
VISION_MODEL=claude-sonnet-4-5
GENERATOR_MODEL=claude-sonnet-4-5
ROUTER_MODEL=claude-haiku-4-5
MAX_PAGES=0               # 0 = all pages; set small (e.g. 12) for quick tests
SPEECH_KEY=               # optional — blank => browser voice fallback
SPEECH_REGION=
```

### Frontend (Vite + React · port 5173)
```bash
cd frontend
npm install
npm run dev               # proxies /api to the backend
```

## Using it in front of a client
1. **Load proposal** and pick a `.pdf`.
2. Watch it design visuals section by section; wait for the **Live** badge.
3. Press the mic and ask a question — the matching visual appears and speaks; related
   views auto-advance (or step with ← / →).

## Layout
```
backend/app/
  main.py          routes: /upload /status /document /query /speech/token
  pdf_ingest.py    rasterize PDF pages (PyMuPDF)
  sectionizer.py   vision section detection with continuity across pages
  generator.py     section → studio SVG(s) + summary + questions (Claude vision)
  index_store.py   MiniLM embeddings + FAISS retrieval
  router_llm.py    compose the spoken narration
  store.py         in-memory document + retrieval + processing state
  speech.py        mint short-lived Azure Speech tokens
frontend/src/
  App.tsx          welcome / processing / live views
  store.ts         zustand state + voice flow + multi-visual answer sequence
  speech.ts        Azure Speech SDK with Web Speech fallback
  components/       InfosysLogo, LoadButton, ProcessingOverlay, SlideStage,
                    StageNav, MicButton, CaptionBar
```
