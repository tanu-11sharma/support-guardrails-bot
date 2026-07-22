"""
Synthetic FAQ knowledge base for a fictional product ("Nimbus", a made-up
file-sync app). Standing in for a real support knowledge base / vector
store — small enough to keyword-match directly, no embeddings needed for
this demo.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class FaqEntry:
    keywords: list[str]
    question: str
    answer: str


FAQS: list[FaqEntry] = [
    FaqEntry(
        keywords=["reset", "password", "forgot"],
        question="How do I reset my password?",
        answer=(
            "Go to Settings > Account > Reset Password, then follow the "
            "emailed link. Links expire after 30 minutes."
        ),
    ),
    FaqEntry(
        keywords=["sync", "not syncing", "won't sync", "stuck syncing"],
        question="Why isn't my file syncing?",
        answer=(
            "Check that background sync is enabled in Settings > Sync, and "
            "that you have at least 100MB of free space. Restarting the app "
            "resolves most stuck syncs."
        ),
    ),
    FaqEntry(
        keywords=["cancel", "subscription", "billing", "refund"],
        question="How do I cancel my subscription?",
        answer=(
            "Go to Settings > Billing > Manage Plan > Cancel Subscription. "
            "You'll keep access until the end of the current billing period."
        ),
    ),
    FaqEntry(
        keywords=["storage", "space", "quota", "limit"],
        question="How much storage do I get?",
        answer=(
            "Free accounts include 5GB. Paid plans start at 100GB. Check "
            "current usage under Settings > Storage."
        ),
    ),
    FaqEntry(
        keywords=["delete account", "close account", "remove account"],
        question="How do I delete my account?",
        answer=(
            "Go to Settings > Account > Delete Account. This is permanent "
            "and removes all synced files after a 14-day grace period."
        ),
    ),
]


def search_faq(query: str) -> FaqEntry | None:
    """Return the first FAQ entry whose keyword list matches the query,
    or None if nothing matches."""
    lower = query.lower()
    for entry in FAQS:
        if any(kw in lower for kw in entry.keywords):
            return entry
    return None
