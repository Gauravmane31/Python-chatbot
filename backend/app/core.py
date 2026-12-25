"""Centralized backend configuration with environment variable overrides."""

from __future__ import annotations
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("PPC_DATA_DIR", str(ROOT / "data")))
MODELS_DIR = Path(os.getenv("PPC_MODELS_DIR", str(ROOT / "models")))
REPORTS_DIR = Path(os.getenv("PPC_REPORTS_DIR", str(ROOT / "reports")))

KNOWLEDGE_PATH = DATA_DIR / "knowledge_base.json"
TAXONOMY_PATH = DATA_DIR / "taxonomy.json"
VECTORIZER_PATH = MODELS_DIR / "tfidf_vectorizer.pkl"
METADATA_PATH = MODELS_DIR / "metadata.json"
FEEDBACK_PATH = DATA_DIR / "feedback.json"
CONVERSATIONS_PATH = DATA_DIR / "conversations.json"
EVAL_SUMMARY_PATH = REPORTS_DIR / "evaluation" / "evaluation_summary.json"
METHOD_COMPARISON_PATH = REPORTS_DIR / "evaluation" / "method_comparison.json"
BASELINE_EVAL_PATH = REPORTS_DIR / "baseline" / "baseline_evaluation_summary.json"
KB_AUDIT_PATH = REPORTS_DIR / "kb_audit.json"
CODE_VALIDATION_PATH = REPORTS_DIR / "code_validation_report.json"

MAX_CONVERSATIONS = int(os.getenv("PPC_MAX_CONVERSATIONS", "200"))
MAX_MESSAGES_PER_CONVERSATION = int(os.getenv("PPC_MAX_MESSAGES_PER_CONV", "200"))
MAX_REQUEST_BYTES = int(os.getenv("PPC_MAX_REQUEST_BYTES", "65536"))
MAX_FEEDBACK_ENTRIES = int(os.getenv("PPC_MAX_FEEDBACK_ENTRIES", "5000"))

ALLOWED_ORIGINS = [
    o.strip()
    for o in os.getenv(
        "PPC_ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174",
    ).split(",")
    if o.strip()
]
