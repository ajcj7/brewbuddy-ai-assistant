# BrewBuddy AI Assistant

A small, complete AI shop assistant: **FastAPI** backend + **RAG with ChromaDB** + guardrails + a chat widget + **Docker**.

```
Browser widget  ->  POST /chat  ->  guardrails  ->  retriever (RAG)  ->  LLM  ->  answer
```

## Run locally (Python 3.10+)

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000 and click "Ask BrewBuddy". API docs: http://127.0.0.1:8000/docs

- First start downloads a small embedding model (~80 MB) - wait for "Retriever: vector" in the terminal.
- Works with NO API key (demo mode shows the retrieved catalog text).
- Want real AI answers? `cp .env.example .env` and set `OPENAI_API_KEY`.
- Want the simple version? Set `RETRIEVER_MODE=brute_force` (no model download).

Test it: `python try_questions.py`

## Run with Docker

```bash
docker compose up --build
```
Open http://localhost:8000

## Publish on GitHub

```bash
git init
git add .
git commit -m "BrewBuddy AI assistant"
git branch -M main
# create an EMPTY repo on github.com first, then:
git remote add origin https://github.com/<your-username>/brewbuddy-ai-assistant.git
git push -u origin main
```
`.env` is in `.gitignore`, so your API key is never uploaded. Never commit keys.

## Live demo (free)

GitHub Pages only hosts static files and cannot run Python, so deploy the backend on Render
(it serves the widget too, so one link is your whole demo):

1. render.com -> New -> Web Service -> connect your GitHub repo.
2. Runtime: Docker (Render finds the Dockerfile). Instance type: Free.
3. Environment variables: `RETRIEVER_MODE=brute_force` if the free 512 MB memory is too small
   for ChromaDB; optionally `OPENAI_API_KEY`.
4. Deploy, then open the `https://<name>.onrender.com` link. Put it in your README and resume.

Free instances sleep when idle, so the first request after a pause takes ~30-60 seconds.
Alternative with more memory: a Hugging Face Space (Docker) - add `app_port: 8000` to the
README front matter.

## Project map

| File | Job |
|---|---|
| `app/main.py` | FastAPI app and `/chat` endpoint |
| `app/guardrails.py` | What the bot refuses |
| `app/retriever_brute_force.py` | Version 1: simple word matching |
| `app/retriever_vector.py` | Version 2: ChromaDB meaning search |
| `app/llm.py` | Writes the final answer (OpenAI or demo mode) |
| `data/products.json` | The "private knowledge" the bot answers from |
| `static/index.html` | The chat widget |
