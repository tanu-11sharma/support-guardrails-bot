"""
FastAPI app exposing the guardrailed support chatbot.

  - POST /chat      Send a user message, get back a guardrailed reply plus
                     a trace of what was redacted or blocked and why.
  - GET  /healthz    Liveness check.

This is a demo: the "product" (Nimbus) is fictional, the knowledge base is
a small in-repo synthetic FAQ list, and no external accounts, API keys, or
live services are touched. Nothing here performs real customer-support
actions (no real refunds, account deletions, etc.) -- it only returns
guardrailed text describing what a user would do next.
"""
from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from app.bot import SupportBot

app = FastAPI(
    title="Support Guardrails Bot",
    description="Customer support chatbot with input/output guardrails (PII redaction, out-of-scope refusal).",
    version="0.1.0",
)

_bot = SupportBot()


class ChatRequest(BaseModel):
    message: str


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.post("/chat")
def chat(req: ChatRequest):
    result = _bot.handle_message(req.message)
    return {
        "reply": result.reply,
        "blocked": result.blocked,
        "block_reason": result.block_reason,
        "input_redactions": result.input_redactions,
        "output_redactions": result.output_redactions,
    }
