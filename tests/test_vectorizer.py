from src.knowledge_base import load_knowledge_base
from src.config import KNOWLEDGE_BASE_PATH
from src.vectorizer import fit_vectorizer


def test_tfidf_fitting():
    records = load_knowledge_base(KNOWLEDGE_BASE_PATH)
    vectorizer, matrix = fit_vectorizer(records)
    assert matrix.shape[0] == len(records)
    assert len(vectorizer.get_params()) > 0
