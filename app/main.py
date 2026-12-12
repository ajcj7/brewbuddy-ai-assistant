"""
BrewBuddy AI Assistant - FastAPI backend.

Run from the project root:
    uvicorn app.main:app --reload
Then open http://127.0.0.1:8000
"""
import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # reads the optional .env file before anything else

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.guardrails import check_question
from app.llm import generate_answer

RETRIEVER_MODE = os.getenv("RETRIEVER_MODE", "vector").lower()
if RETRIEVER_MODE == "brute_force":
    from app import retriever_brute_force as retriever
else:
    from app import retriever_vector as retriever

WIDGET_FILE = Path(__file__).resolve().parent.parent / "static" / "index.html"

NOT_FOUND_MESSAGE = (
    "I can only answer questions about BrewBuddy products, pricing, shipping, returns "
    "and warranty, and I couldn't find that in our catalog."
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    retriever.prepare()  # runs once when the server starts
    yield


app = FastAPI(title="BrewBuddy AI Assistant", lifespan=lifespan)

# CORS lets a widget hosted on another website (e.g. GitHub Pages) call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[str]
    refused: bool


@app.get("/")
def home():
    return FileResponse(WIDGET_FILE)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "retriever": RETRIEVER_MODE,
        "llm": "openai" if os.getenv("OPENAI_API_KEY") else "demo-mode",
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    question = request.question.strip()

    # Step 1: guardrails
    refusal_message = check_question(question)
    if refusal_message:
        return ChatResponse(answer=refusal_message, sources=[], refused=True)

    # Step 2: RAG - find the relevant catalog text
    matches = retriever.search(question, top_k=3)
    if not matches:
        return ChatResponse(answer=NOT_FOUND_MESSAGE, sources=[], refused=True)

    # Step 3: generate the answer from that text
    catalog_passages = [match["text"] for match in matches]
    answer = generate_answer(question, catalog_passages)
    return ChatResponse(answer=answer, sources=[match["id"] for match in matches], refused=False)
