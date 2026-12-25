"""Text preprocessing, conservative typo correction, and query normalization for Python QA."""

from __future__ import annotations
import re
import unicodedata

# Preserve Python technical symbols: * + - = != := : . _ # ( ) [ ] { } / > <
# Strip standalone exclamation marks (while keeping `!=`) and stray quotes.
PUNCTUATION_PATTERN = re.compile(r"!(?!=)|[^\w\s*._+\-#()\[\]{}=!:/><]")
WHITESPACE_PATTERN = re.compile(r"\s+")
CODE_TOKEN_RE = re.compile(r"[()\[\]{}=._*:<>`]")
FENCED_OR_QUOTED_CODE_RE = re.compile(r"(```[\s\S]*?```|`[^`]+`)")

# Conservative typo & abbreviation normalization strictly for Python terminology & question words.
# Never modifies code tokens, identifiers with punctuation, or unrelated English words.
TERM_NORMALIZATION: dict[str, str] = {
    # Common question-word typos
    "waht": "what",
    "wht": "what",
    "hwat": "what",
    "explan": "explain",
    "expalin": "explain",
    "explian": "explain",
    "differnce": "difference",
    "diffrence": "difference",
    "diference": "difference",
    "betwen": "between",
    "btwn": "between",
    # Python & core terminology typos
    "pythn": "python",
    "pyhton": "python",
    "pytohn": "python",
    "pyton": "python",
    "pthon": "python",
    "lsit": "list",
    "lits": "list",
    "lst": "list",
    "lisst": "list",
    "tupl": "tuple",
    "tupple": "tuple",
    "tupls": "tuples",
    "tuplse": "tuples",
    "dictonary": "dictionary",
    "dictionery": "dictionary",
    "dictionry": "dictionary",
    "dictinary": "dictionary",
    "dict": "dictionary",
    "dicts": "dictionaries",
    "functon": "function",
    "fucntion": "function",
    "funtion": "function",
    "funciton": "function",
    "func": "function",
    "fn": "function",
    "decorater": "decorator",
    "decoraters": "decorators",
    "decrator": "decorator",
    "decor": "decorator",
    "genrator": "generator",
    "generater": "generator",
    "iterater": "iterator",
    "itertor": "iterator",
    "recusrion": "recursion",
    "recurison": "recursion",
    "recursiv": "recursive",
    "asynco": "asyncio",
    "asynch": "async",
    "inheretance": "inheritance",
    "inheritanse": "inheritance",
    "inhertance": "inheritance",
    "polymorfism": "polymorphism",
    "polymorphsim": "polymorphism",
    "encapsulaton": "encapsulation",
    "encapsultion": "encapsulation",
    "comprehensons": "comprehensions",
    "comprehenshion": "comprehension",
    "comprehention": "comprehension",
    "excption": "exception",
    "excp": "exception",
    "excepion": "exception",
    "looop": "loop",
    "loosp": "loops",
    "statment": "statement",
    "varible": "variable",
    "variabel": "variable",
    "moduel": "module",
    "packge": "package",
    "clsas": "class",
    "strnig": "string",
    "bulean": "boolean",
    "imutable": "immutable",
    "mutabel": "mutable",
    "virtul": "virtual",
    "envirnoment": "environment",
    "environmnt": "environment",
    "fstring": "f-string",
    "fstrings": "f-strings",
    # Technical acronyms / abbreviations
    "oop": "object oriented programming",
    "oops": "object oriented programming",
    "venv": "virtual environment",
    "gil": "gil global interpreter lock",
    "mro": "mro method resolution order",
    "legb": "legb scope",
    "abc": "abc abstract base class",
    "df": "dataframe pandas",
    "regex": "regex regular expression",
    "ml": "machine learning",
    "sklearn": "scikit-learn",
    "dp": "dynamic programming",
    "bfs": "bfs breadth first search",
    "dfs": "dfs depth first search",
    # Hinglish -> English helpers
    "kya": "",
    "hai": "",
    "hota": "",
    "hoti": "",
    "kaise": "how",
    "kaam": "work",
    "karta": "",
    "karti": "",
    "farak": "difference",
    "antar": "difference",
    "batao": "explain",
    "samjhao": "explain",
    "matlab": "meaning",
    "aur": "and",
    "me": "in",
    "mein": "in",
    "ke": "",
    "ka": "",
    "ki": "",
}

# Note: "python" is intentionally NOT stripped unconditionally here — see content_tokens()
# so queries like "python" or "what is python" still match py001 in BM25 & overlap scoring.
BASE_STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "to", "of", "in", "on",
    "for", "with", "at", "by", "from", "as", "it", "this", "that", "what", "how",
    "why", "when", "where", "which", "who", "do", "does", "did", "can", "could",
    "should", "would", "i", "me", "my", "you", "your", "please", "explain",
    "tell", "about", "use", "used", "using", "work", "works", "want",
    "know", "need", "show", "give", "example", "between", "difference", "and", "or",
}

PHRASE_REPLACEMENTS: list[tuple[str, str]] = [
    ("list comp", "list comprehension"),
    ("dict comp", "dict comprehension"),
    ("shallow vs deep copy", "shallow copy deep copy"),
    ("global interpreter lock", "gil global interpreter lock"),
    ("method resolution order", "mro method resolution order"),
    ("if __name__", "__name__ __main__"),
    ("match case", "match-case pattern matching"),
]


def _is_code_like_query(text: str) -> bool:
    if "\n" in text or "```" in text:
        return True
    return bool(re.search(r"\b(def|class|import|from|lambda|for|while|try)\b\s+\w+.*[:(]", text))


def normalize_text(text: str) -> str:
    """Normalize text while retaining Python technical tokens and stripping stray punctuation/quotes."""
    if not isinstance(text, str):
        raise TypeError("Text must be a string")
    text = unicodedata.normalize("NFKC", text).lower().strip()
    # Replace backticks with spaces and strip stray leading/trailing quotes on prose words
    text = text.replace("`", " ")
    text = re.sub(r"(?:^|\s)['\"]+|['\"]+(?=\s|$)", " ", text)
    text = PUNCTUATION_PATTERN.sub(" ", text)
    text = WHITESPACE_PATTERN.sub(" ", text)
    return text.strip()


def expand_query_with_corrections(text: str) -> tuple[str, list[tuple[str, str]]]:
    """Normalize a query and apply conservative typo/synonym expansion without altering code."""
    if not isinstance(text, str):
        raise TypeError("Text must be a string")

    corrections: list[tuple[str, str]] = []
    # Preserve fenced / inline code blocks untouched from typo rewriting
    if _is_code_like_query(text):
        cleaned = normalize_text(text)
        return cleaned, corrections

    cleaned = normalize_text(text)
    for src, dst in PHRASE_REPLACEMENTS:
        if src in cleaned:
            cleaned = cleaned.replace(src, dst)

    tokens: list[str] = []
    for tok in cleaned.split():
        # Never touch code-like tokens (e.g. items=[], foo.bar, *args, ==, !=)
        if CODE_TOKEN_RE.search(tok) or tok in {"==", "!=", ":=", "->", "//", "**"}:
            tokens.append(tok)
            continue
        # Strip stray trailing punctuation on plain words
        core = tok.strip(".,:;?'\"")
        if not core:
            continue
        mapped = TERM_NORMALIZATION.get(core, core)
        if mapped != core and mapped and len(core) >= 3 and core not in {
            "dict", "dicts", "func", "fn", "oop", "oops", "venv", "gil", "mro",
            "legb", "abc", "df", "regex", "ml", "sklearn", "dp", "bfs", "dfs",
            "aur", "kaise", "kaam", "farak", "antar", "batao", "samjhao", "matlab", "mein",
        }:
            corrections.append((core, mapped))
        if mapped:
            tokens.append(mapped)
    expanded = WHITESPACE_PATTERN.sub(" ", " ".join(tokens)).strip()
    return expanded, corrections


def expand_query(text: str) -> str:
    """Normalize a user question and apply conservative typo/synonym expansion."""
    expanded, _ = expand_query_with_corrections(text)
    return expanded


def tokenize(text: str) -> list[str]:
    """Return normalized tokens preserving technical syntax."""
    return normalize_text(text).split()


def content_tokens(text: str) -> list[str]:
    """Return informative tokens for BM25 and overlap scoring.

    Keeps 'python' when it is the only substantive token (e.g. 'python', 'what is python',
    'waht is python') so introductory queries match the Python introduction entry properly.
    """
    expanded = expand_query(text)
    all_toks = [t for t in expanded.split() if t]
    non_stop = [t for t in all_toks if t not in BASE_STOPWORDS]
    # Remove generic modifier 'python' ONLY when other informative tokens are present
    if len(non_stop) > 1 and "python" in non_stop:
        filtered = [t for t in non_stop if t != "python"]
        if filtered:
            return filtered
    if non_stop:
        return non_stop
    # Short operator queries like 'is' or 'in'
    return [t for t in all_toks if t in {"is", "in", "or", "and"} and len(all_toks) <= 3]
