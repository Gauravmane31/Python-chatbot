from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
MODELS_DIR = PROJECT_ROOT / "models"
REPORTS_DIR = PROJECT_ROOT / "reports"
KNOWLEDGE_BASE_PATH = DATA_DIR / "knowledge_base.json"
EVALUATION_PATH = DATA_DIR / "evaluation_questions.json"
FEEDBACK_PATH = DATA_DIR / "feedback.json"
VECTORIZER_PATH = MODELS_DIR / "tfidf_vectorizer.pkl"
METADATA_PATH = MODELS_DIR / "metadata.json"
DEFAULT_THRESHOLD = 0.20
