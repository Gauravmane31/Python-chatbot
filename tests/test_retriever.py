import pytest

from src.config import KNOWLEDGE_BASE_PATH, VECTORIZER_PATH
from src.knowledge_base import load_knowledge_base
from src.retriever import Retriever


@pytest.fixture
def retriever():
    return Retriever.from_paths(KNOWLEDGE_BASE_PATH, VECTORIZER_PATH, threshold=0.33)


def test_direct_retrieval(retriever):
    result = retriever.retrieve("What is a Python list?")
    assert result["matches"]
    assert result["matches"][0]["record"]["id"] == "py015"


def test_top3(retriever):
    result = retriever.retrieve("How does inheritance work?", top_k=3)
    assert len(result["matches"]) == 3


def test_empty_question(retriever):
    result = retriever.retrieve(" ")
    assert not result["accepted"]


def test_out_of_domain_fallback(retriever):
    result = retriever.retrieve("What is the capital of France?")
    assert not result["accepted"]
