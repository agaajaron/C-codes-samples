# LumenIQ

An AI-powered search assistant that answers questions with cited web sources, in the spirit of Perplexity. Built with FastAPI, React, and a pluggable choice of LLMs — switch between **general-purpose** models (Claude, Llama) and **specialized** domain models (Meditron, BioMistral for medical questions) right from the UI.

## How it works

1. You type a question.
2. The backend searches the web with **Tavily** and grabs the top sources.
3. The selected LLM reads those sources and streams back a markdown answer with inline citations like `[1]`, `[2]`.
4. The UI renders the streaming answer, a sources sidebar, and follow-up questions in real time over Server-Sent Events.

General models use a broad system prompt aimed at comprehensive, well-cited answers. Specialized medical models get domain-specific framing (precise clinical terminology, a consensus-vs-emerging-findings distinction, and a closing disclaimer that the answer isn't medical advice).

## Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- A **[Tavily](https://tavily.com)** API key — required, powers web search (free tier available)
- At least one LLM backend configured (see [Model options](#model-options) — Claude is the default)

## Quick start

```bash
# 1. Configure secrets
cp backend/.env.example backend/.env
# then edit backend/.env and fill in the keys you have

# 2. Run both servers
chmod +x start.sh
./start.sh
```

Open **http://localhost:3000**. The script installs dependencies on first run and starts:
- Backend (FastAPI) → http://localhost:8000
- Frontend (Vite) → http://localhost:3000

Press `Ctrl+C` to stop both.

## Manual setup

If you'd rather run things yourself instead of `start.sh`:

**Backend**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend** (second terminal)
```bash
cd frontend
npm install
npm run dev
```

## Model options

Pick a model from the dropdown in the UI — it's grouped into **General-purpose** and **Specialized (medical)**. Each needs different setup:

| Model | Category | Backend | Setup |
|---|---|---|---|
| **Claude Opus** (default) | General | Anthropic API | `ANTHROPIC_API_KEY` in `backend/.env` — [console.anthropic.com](https://console.anthropic.com) |
| **Llama 3.1 8B** (local) | General | Ollama, on your machine | Install [Ollama](https://ollama.com), `ollama pull llama3.1` |
| **Llama 3.3 70B** (Groq cloud) | General | Groq API | `GROQ_API_KEY` in `backend/.env` — [console.groq.com](https://console.groq.com) |
| **Meditron 7B** (local, medical) | Specialized | Ollama, on your machine | Install Ollama, `ollama pull meditron` |
| **BioMistral 7B** (local, medical) | Specialized | Ollama, on your machine | Install Ollama, `ollama pull biomistral` |

You only need credentials for the models you actually plan to use — `TAVILY_API_KEY` is the only one that's always required.

### Running local models with Ollama

1. Install Ollama from [ollama.com](https://ollama.com) and make sure it's running (`ollama serve` — usually starts automatically after install).
2. Pull whichever model(s) you want:
   ```bash
   ollama pull llama3.1     # general-purpose, ~8GB RAM
   ollama pull meditron     # medical — clinical guidelines & literature
   ollama pull biomistral   # medical — biomedical literature (PubMed Central)
   ```
3. Pick the matching option in LumenIQ's model dropdown. No API key required — everything runs on your machine.

If `OLLAMA_BASE_URL` is unset, LumenIQ assumes Ollama is at `http://localhost:11434` (the default). If a local model isn't pulled or Ollama isn't running, the answer panel shows an inline message explaining how to fix it instead of failing silently.

> **About the medical models:** Meditron and BioMistral are research models tuned on clinical/biomedical text. They're useful for exploring health-related questions in depth, but their answers — like the rest of this app's — are informational only and **not a substitute for professional medical advice**.

## Environment variables (`backend/.env`)

| Variable | Required for | Where to get it |
|---|---|---|
| `TAVILY_API_KEY` | Every search | [tavily.com](https://tavily.com) |
| `ANTHROPIC_API_KEY` | Claude Opus | [console.anthropic.com](https://console.anthropic.com) |
| `GROQ_API_KEY` | Llama 3.3 70B (Groq cloud) | [console.groq.com](https://console.groq.com) |
| `OLLAMA_BASE_URL` | Local models (optional) | Defaults to `http://localhost:11434` |

## Project structure

```
backend/
├── main.py                    FastAPI app — /api/search (SSE), /api/models, /api/health
├── search.py                  Tavily web search integration
├── llm.py                     Builds prompts (general vs. specialized), streams answers, generates follow-ups
├── model_registry.py          Registry of available models → provider factories, grouped by category
├── providers/
│   ├── base.py                Common provider interface (stream / complete)
│   ├── anthropic_provider.py  Claude via the Anthropic API
│   ├── ollama_provider.py     Local models via Ollama (Llama, Meditron, BioMistral, ...)
│   └── groq_provider.py       Hosted Llama via the Groq API
└── requirements.txt

frontend/
└── src/
    ├── App.jsx                Layout, state machine, SSE stream parsing
    └── components/
        ├── SearchBar.jsx          Query input + deep-search toggle
        ├── ModelSelector.jsx      Grouped model dropdown (fetches /api/models)
        ├── AnswerStream.jsx       Streaming markdown renderer + citation styling
        ├── Sources.jsx            Source cards with favicons
        └── RelatedQuestions.jsx   Clickable follow-up questions
```

## Adding more models

Drop an entry into `_REGISTRY` in `backend/model_registry.py`:

```python
"my-model-id": {
    "label": "Display name shown in the dropdown",
    "category": "general",  # or "specialized"
    "description": "Shown as a tooltip",
    "factory": lambda: OllamaProvider("ollama-model-name"),  # or AnthropicProvider / GroqProvider
},
```

If it needs a backend that doesn't exist yet, implement `LLMProvider` (`stream` + `complete`, see `backend/providers/base.py`) — that's the only interface the rest of the app depends on. To change how specialized models are prompted, edit `SPECIALIZED_MEDICAL_SYSTEM_PROMPT` in `backend/llm.py`.
