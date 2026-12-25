"""Transparent conversation-context resolver for follow-up questions."""

from __future__ import annotations
import re

COMPARE_BOTH_RE = re.compile(r"^\s*(compare both|compare them|difference between them|compare those|which is better|how do they differ)\s*\??\s*$", re.I)
WHAT_ABOUT_RE = re.compile(r"^\s*(what about|how about|and what about|now explain|tell me about)\s+(.+?)\s*\??\s*$", re.I)
ELABORATE_RE = re.compile(
    r"^\s*(show (?:a )?(?:practical )?example|give (?:an? )?example|example please|"
    r"explain (?:it )?(?:simpler|more|in detail|again|simply)|more detail(?:s)?|"
    r"why does that happen|common mistakes\??|mistakes\??|when should i use (?:it|that)\??|"
    r"what(?:'s| is) next\??|time complexity\??|complexity\??|how does (?:it|that) work\??)\s*$",
    re.I,
)


def _extract_recent_topics(messages: list[dict], limit: int = 2) -> list[str]:
    """Extract the most recent matched topics/questions from assistant turns."""
    topics: list[str] = []
    for msg in reversed(messages):
        if msg.get("role") != "assistant":
            continue
        resp = msg.get("response") or {}
        if not resp.get("accepted"):
            continue
        topic = resp.get("topic") or resp.get("matched_question")
        if topic and topic not in topics:
            topics.append(str(topic))
        if len(topics) >= limit:
            break
    return list(reversed(topics))


def resolve_context(question: str, messages: list[dict] | None) -> dict:
    """Resolve follow-up references using prior conversation turns transparently."""
    if not messages:
        return {"effective_query": question, "context_used": False, "resolved_from": [], "followup_mode": None}

    q = question.strip()
    recent = _extract_recent_topics(messages, limit=2)
    if not recent:
        return {"effective_query": question, "context_used": False, "resolved_from": [], "followup_mode": None}

    if COMPARE_BOTH_RE.match(q) and len(recent) >= 2:
        t1, t2 = recent[-2], recent[-1]
        return {
            "effective_query": f"difference between {t1} and {t2}",
            "context_used": True,
            "resolved_from": [t1, t2],
            "followup_mode": "compare_previous",
        }

    m = WHAT_ABOUT_RE.match(q)
    if m:
        new_subject = m.group(2).strip()
        prev = recent[-1]
        return {
            "effective_query": f"{new_subject} in Python",
            "context_used": True,
            "resolved_from": [prev],
            "followup_mode": "topic_switch",
            "compare_candidate": prev,
        }

    if ELABORATE_RE.match(q):
        prev = recent[-1]
        ql = q.lower()
        mode = "example" if "example" in ql else (
            "mistakes" if "mistake" in ql else (
                "complexity" if "complexity" in ql else (
                    "simpler" if "simpl" in ql else (
                        "next" if "next" in ql else "detail"
                    )
                )
            )
        )
        return {
            "effective_query": f"{prev} {q}",
            "context_used": True,
            "resolved_from": [prev],
            "followup_mode": mode,
        }

    return {"effective_query": question, "context_used": False, "resolved_from": [], "followup_mode": None}
