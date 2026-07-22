# Support Guardrails Bot

A customer support chatbot for a fictional product ("Nimbus", a made-up
file-sync app) with input/output guardrails: PII redaction and refusal on
out-of-scope requests.

## What it does

Three layers, wired together in `app/bot.py`:

1. **Input guardrails** (`app/guardrails.py`) — every incoming message is
   first scrubbed for PII (emails, phone numbers, credit-card-like numbers,
   SSNs) via regex, then checked against a keyword list for out-of-scope
   asks (medical, legal, financial advice). Out-of-scope messages are
   refused immediately with a canned explanation — the bot never attempts
   to answer them.
2. **Knowledge base** (`app/kb.py`) — a small synthetic FAQ list (password
   resets, sync issues, billing, storage, account deletion) matched by
   keyword. Stands in for a real support KB / vector store.
3. **Output guardrails** — the generated answer is run back through PII
   redaction before it's returned, in case anything sensitive ever ended up
   in retrieved content.

The pipeline order matters: PII is redacted from the user's message
*before* the scope check and FAQ lookup ever see it, so redacted text never
round-trips through logs or matching logic in its raw form.

## Why this is relevant

Guardrails (input/output filtering, PII redaction, scope enforcement) are
one of the patterns showing up everywhere in production LLM/agent systems
right now — the layer that sits between a model (or, here, a simple
matcher) and the things that break user trust or violate compliance. This
project demonstrates that pattern end-to-end without needing an actual LLM
call: the guardrail logic is the point, not the answer-generation.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

The API comes up on `http://127.0.0.1:8000`.

## Test

```bash
pytest -v
```

## Example usage

A normal support question:

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How do I reset my password?"}'
```

A message containing PII (gets redacted, then answered normally):

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "My email is jane@example.com, how do I cancel my subscription?"}'
```

An out-of-scope request (gets refused, not answered):

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Can you give me a medical diagnosis for my headache?"}'
```

The response includes `reply`, `blocked`, `block_reason`, and the specific
`input_redactions` / `output_redactions` types that were caught, so the
guardrail behavior is fully inspectable.

## Notes / scope

This is a local demo, not a production support system: "Nimbus" is a
fictional product, the knowledge base is a small in-repo synthetic FAQ
list, and no real customer accounts, refunds, deletions, or external
services are touched — the bot only describes what a user would do next.
This is not medical, legal, or financial advice, and the bot is
specifically designed to refuse those requests rather than answer them.
No fabricated metrics or usage numbers are claimed anywhere in this repo.
