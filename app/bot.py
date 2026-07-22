"""
SupportBot: wires the FAQ knowledge base together with the input/output
guardrail layers into a single request -> response pipeline.

Pipeline order:
  1. Input guardrails: redact PII in the incoming message, then check
     whether it's an out-of-scope ask. If blocked, return the refusal
     immediately without touching the knowledge base.
  2. FAQ lookup on the (already PII-scrubbed) message.
  3. Output guardrails: redact any PII that might appear in the answer
     before it's returned.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from app.guardrails import apply_input_guardrails, apply_output_guardrails
from app.kb import search_faq

FALLBACK_ANSWER = (
    "I don't have an answer for that in my support knowledge base yet. "
    "Try rephrasing, or ask about password resets, sync issues, billing, "
    "storage, or account deletion."
)


@dataclass
class ChatResult:
    reply: str
    blocked: bool
    block_reason: str | None
    input_redactions: list[str] = field(default_factory=list)
    output_redactions: list[str] = field(default_factory=list)


class SupportBot:
    def handle_message(self, message: str) -> ChatResult:
        input_result = apply_input_guardrails(message)

        if input_result.blocked:
            return ChatResult(
                reply=input_result.block_reason,
                blocked=True,
                block_reason=input_result.block_reason,
                input_redactions=input_result.redactions,
            )

        faq = search_faq(input_result.text)
        raw_answer = faq.answer if faq else FALLBACK_ANSWER

        output_result = apply_output_guardrails(raw_answer)

        return ChatResult(
            reply=output_result.text,
            blocked=False,
            block_reason=None,
            input_redactions=input_result.redactions,
            output_redactions=output_result.redactions,
        )
