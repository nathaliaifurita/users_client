"""FastAPI server that answers questions with retrieved Qdrant context."""

import os
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, HTTPException, Request

from client.openai_chat import OpenAIChatClient
from client.qdrant_http import DEFAULT_QDRANT_URL
from client.rag import RagClient, build_prompt


def load_clients():
    """Create RAG and chat clients from environment variables."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY is required")
    qdrant_url = os.environ.get("QDRANT_URL") or DEFAULT_QDRANT_URL
    return RagClient(api_key, qdrant_url=qdrant_url), OpenAIChatClient(api_key)


@asynccontextmanager
async def lifespan(fastapi_app):
    """Load API clients when the server starts."""
    fastapi_app.state.rag, fastapi_app.state.chat_client = load_clients()
    yield


app = FastAPI(lifespan=lifespan)


@app.post("/ask")
async def ask(request: Request):
    """Search docs, build a prompt, and return the chat answer."""
    try:
        body = await request.json()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="question is required") from exc

    question = body.get("question") if isinstance(body, dict) else None
    if not isinstance(question, str) or not question:
        raise HTTPException(status_code=400, detail="question is required")

    docs = request.app.state.rag.search(question)
    prompt = build_prompt(question, docs)
    answer = request.app.state.chat_client.chat(
        [{"role": "user", "content": prompt}]
    )
    return {"answer": answer}


if __name__ == "__main__":
    uvicorn.run(app, port=8000)
