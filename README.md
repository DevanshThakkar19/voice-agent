# Voice Agent

Real-time voice AI assistant: speech-to-text → LLM → text-to-speech, with a React UI and optional document RAG.

## Features

- Live voice conversation over WebSockets
- Whisper STT + OpenAI LLM (optional) + TTS
- Conversation memory / multi-turn chat
- Optional multimodal RAG (Neo4j + Qdrant) for document-grounded answers
- FastAPI backend + Vite/React frontend

## Stack

| Layer | Tech |
|-------|------|
| Backend | Python, FastAPI, WebSockets, Whisper |
| Frontend | React, Vite |
| Optional RAG | Neo4j, Qdrant, Docker Compose |

## Quick Start

```bash
git clone https://github.com/DevanshThakkar19/voice-agent.git
cd voice-agent
cp .env.example .env   # add OPENAI_API_KEY for full LLM quality
```

### Backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

If your entrypoint differs, use:

```bash
python backend/main.py
```

### Frontend (new terminal)

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL (usually `http://localhost:3000` or `5173`), allow microphone access, and talk.

### Optional: `./start.sh`

Convenience script if present — still requires deps installed.

## Optional RAG

```bash
docker compose up -d
# follow RAG_SETUP.md for indexing docs
```

## Notes

- First Whisper run may download a model (needs network + disk).
- Without `OPENAI_API_KEY`, STT still works; LLM responses are limited.
- Do **not** commit `.env` — only `.env.example` is in the repo.

## Author

**Devansh Thakkar** — MS Artificial Intelligence, Northeastern University  
[github.com/DevanshThakkar19](https://github.com/DevanshThakkar19)
