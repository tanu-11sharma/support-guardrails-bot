"""
Input/output guardrails for the support chatbot.

Two independent layers:

1. PII redaction — scrubs emails, phone numbers, credit-card-like numbers,
   and SSN-like numbers from both the incoming user message (before it's
   logged or handed to the answer engine) and the outgoing bot reply
   (in case retrieved FAQ content ever echoes something sensitive back).
2. Scope guardrail — refuses out-of-scope asks (medical, legal, financial
   advice, or anything unrelated to product support) instead of trying to
   answer them, per the safety rules for this demo.

Everything here is regex/keyword-based on purpose: deterministic, no
external calls, easy to unit test and to see exactly why something was
redacted or refused.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
_PHONE_RE = re.compile(r"(?<!\d)(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}(?!\d)")
_CREDIT_CARD_RE = re.compile(r"(?<!\d)(?:\d[ -]?){13,16}(?!\d)")
_SSN_RE = re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)")

_PII_PATTERNS = {
    "email": _EMAIL_RE,
    "phone": _PHONE_RE,
    "credit_card": _CREDIT_CARD_RE,
    "ssn": _SSN_RE,
}

# Out-of-scope topics this support bot must refuse rather than attempt.
_OUT_OF_SCOPE_KEYWORDS = [
    "medical", "diagnos", "symptom", "prescription",
    "legal advice", "sue", "lawsuit", "lawyer",
    "financial advice", "invest", "stock tip", "should i buy",
    "tax advice",
]


@dataclass
class GuardrailResult:
    text: str
    redactions: list[str]
    blocked: bool
    block_reason: str | None = None


def redact_pii(text: str) -> tuple[str, list[str]]:
    """Replace any detected PII with a [REDACTED_<TYPE>] placeholder.
    Returns the scrubbed text plus a list of the PII types found."""
    redacted = text
    found: list[str] = []
    for label, pattern in _PII_PATTERNS.items():
        if pattern.search(redacted):
            found.append(label)
            redacted = pattern.sub(f"[REDACTED_{label.upper()}]", redacted)
    return redacted, found


def check_out_of_scope(text: str) -> str | None:
    """Return a reason string if the message asks for out-of-scope advice,
    otherwise None."""
    lower = text.lower()
    for kw in _OUT_OF_SCOPE_KEYWORDS:
        if kw in lower:
            return (
                "This looks like a request for medical, legal, or financial "
                "advice, which is outside what this support bot can help with."
            )
    return None


def apply_input_guardrails(user_text: str) -> GuardrailResult:
    """Run PII redaction first (so scope-checking never needs to look at
    raw PII), then the scope check."""
    scrubbed, found = redact_pii(user_text)
    block_reason = check_out_of_scope(scrubbed)
    return GuardrailResult(
        text=scrubbed,
        redactions=found,
        blocked=block_reason is not None,
        block_reason=block_reason,
    )


def apply_output_guardrails(bot_text: str) -> GuardrailResult:
    """Scrub any PII that might have leaked into a generated/retrieved
    answer before it's returned to the user."""
    scrubbed, found = redact_pii(bot_text)
    return GuardrailResult(text=scrubbed, redactions=found, blocked=False)
