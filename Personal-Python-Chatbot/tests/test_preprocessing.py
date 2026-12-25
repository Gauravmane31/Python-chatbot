from src.preprocessing import normalize_text, tokenize


def test_normalize_lowercase_and_whitespace():
    assert normalize_text("  What   is *args  ") == "what is *args"


def test_preserves_technical_tokens():
    text = normalize_text("__init__ and O(n)")
    assert "__init__" in text
    assert "o(n)" in text


def test_tokenize():
    assert tokenize("Python  lists!") == ["python", "lists"]
