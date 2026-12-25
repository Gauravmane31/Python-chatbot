"""Lightweight deterministic query-intent detection for Python questions."""

from __future__ import annotations
import re

from .preprocessing import expand_query

ERROR_TYPES = (
    "TypeError", "ValueError", "AttributeError", "KeyError", "IndexError",
    "NameError", "SyntaxError", "IndentationError", "UnboundLocalError",
    "ImportError", "ModuleNotFoundError", "ZeroDivisionError", "RecursionError",
    "StopIteration", "FileNotFoundError", "RuntimeError", "OverflowError",
    "MemoryError", "PermissionError", "AssertionError", "NotImplementedError",
)
ERROR_RE = re.compile(r"\b(" + "|".join(ERROR_TYPES) + r")\b", re.I)

CODE_FENCE_RE = re.compile(r"```(?:python)?\s*([\s\S]+?)```", re.I)
INLINE_CODE_HINT_RE = re.compile(
    r"(^\s*(def |class |for |while |if |import |from |try:|with |print\(|lambda ))|(\[\]\s*\))|(=.*\[.*\]\s*\*\s*\d)",
    re.M,
)

# Out-of-domain / unsupported technology signals (conservative guardrails)
UNSUPPORTED_TECH_RE = re.compile(
    r"\b(react|angular|vue|svelte|next\.js|nextjs|node\.js|nodejs|express\.js|"
    r"spring boot|kubernetes|k8s|terraform|swiftui|kotlin|rust borrow|unreal engine|"
    r"unity c#|solidity|blockchain smart contract|php laravel|ruby on rails|"
    r"java hashmap|javascript promise|css flexbox|html div)\b",
    re.I,
)

NON_TECH_OOD_RE = re.compile(
    r"\b(capital of|world cup|cricket|football|basketball|recipe|cook |biryani|pasta|"
    r"weather in|forecast|stock market|car engine|bicycle tire|painting|mona lisa|"
    r"louvre|second world war|world war|photosynthesis|relativity|inflation|president of|"
    r"prime minister|hospital|medicine|symptoms|mortgage|house cost|movie|song lyrics)\b",
    re.I,
)


def detect_intent(question: str) -> dict:
    """Classify the user's question intent and extract code/error hints."""
    q = question.strip()
    ql = q.lower()
    # Apply conservative typo normalization on prose queries so 'waht is python' -> 'definition'
    ql_norm = expand_query(q) if "\n" not in q and "```" not in q else ql
    errors = list(dict.fromkeys(m.group(1) for m in ERROR_RE.finditer(q)))
    fenced = CODE_FENCE_RE.findall(q)
    code_snippet = ""
    if fenced:
        code_snippet = fenced[0].strip()
    elif "\n" in q and INLINE_CODE_HINT_RE.search(q):
        lines = q.splitlines()
        start_idx = next(
            (i for i, line in enumerate(lines) if INLINE_CODE_HINT_RE.search(line)),
            0,
        )
        code_snippet = "\n".join(lines[start_idx:]).strip()
    elif re.search(r"\bdef\s+\w+\s*\(.*=\s*\[\s*\]", q):
        m_def = re.search(r"\bdef\s+", q)
        code_snippet = q[m_def.start():].strip() if m_def else q

    is_unsupported_tech = bool(UNSUPPORTED_TECH_RE.search(q)) and "python" not in ql_norm
    is_non_tech_ood = bool(NON_TECH_OOD_RE.search(q))

    if errors:
        intent = "error_explanation"
    elif re.search(r"\b(output|what does this print|what will .* print|result of)\b", ql_norm):
        intent = "output_prediction"
    elif code_snippet or re.search(r"\b(bug|wrong with|fix this|debug|error in)\b", ql_norm):
        intent = "debugging"
    elif re.search(r"\b(vs|versus|difference between|compare|compared to|farak|antar|better than)\b", ql_norm):
        intent = "comparison"
    elif re.search(r"\b(time complexity|space complexity|big[- ]?o|o\(n|o\(log|o\(1\))\b", ql_norm):
        intent = "complexity"
    elif re.search(r"\b(interview|coding question|trap|trick question|two sum|anagram|palindrome)\b", ql_norm):
        intent = "interview"
    elif re.search(r"\b(best practice|anti[- ]?pattern|should i|when to use|recommended|clean code)\b", ql_norm):
        intent = "best_practice"
    elif re.search(r"\b(example|show me|demonstrate|snippet|sample code|write code|implement)\b", ql_norm):
        intent = "code_example"
    elif re.search(r"\b(what should i learn|learn next|roadmap|prerequisite|study path|where to start)\b", ql_norm):
        intent = "learning_recommendation"
    elif re.search(r"\b(sort|search|bfs|dfs|dynamic programming|backtracking|two pointer|sliding window|algorithm)\b", ql_norm):
        intent = "algorithm"
    elif re.search(r"\b(what is|define|meaning of|what are|kya hai|matlab)\b", ql_norm):
        intent = "definition"
    elif re.search(r"\b(how does|how do|why does|why is|explain|describe|kaise|samjhao)\b", ql_norm):
        intent = "explanation"
    else:
        intent = "general"

    return {
        "intent": intent,
        "errors_mentioned": errors,
        "has_code": bool(code_snippet),
        "code_snippet": code_snippet,
        "is_unsupported_tech": is_unsupported_tech,
        "is_non_tech_ood": is_non_tech_ood,
    }
