import json
from datetime import datetime, timezone

import streamlit as st

from src.chatbot import Chatbot
from src.config import (
    KNOWLEDGE_BASE_PATH, VECTORIZER_PATH, METADATA_PATH,
    FEEDBACK_PATH, DEFAULT_THRESHOLD,
)
from src.knowledge_base import load_knowledge_base
from src.retriever import Retriever
from src.utils import append_feedback


st.set_page_config(page_title="Personal Python QA Chatbot", page_icon="🐍", layout="wide")


@st.cache_resource
def load_chatbot():
    records = load_knowledge_base(KNOWLEDGE_BASE_PATH)
    threshold = DEFAULT_THRESHOLD
    if METADATA_PATH.exists():
        metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
        threshold = metadata.get("threshold", DEFAULT_THRESHOLD)
    return Chatbot(Retriever(records, VECTORIZER_PATH, threshold)), records, threshold


chatbot, records, threshold = load_chatbot()
st.title("Personal Python Question-Answering Chatbot")
st.caption("An NLP-powered assistant that retrieves Python programming answers from a curated knowledge base.")

with st.sidebar:
    st.header("Model Information")
    st.metric("Knowledge-base entries", len(records))
    st.write("**Categories:**")
    st.write(", ".join(sorted({record["category"] for record in records})))
    st.write("**Retrieval method:** TF-IDF + cosine similarity")
    st.write("**TF-IDF configuration:** word 1–2 grams + character 3–5 grams")
    st.write(f"**Similarity threshold:** {threshold:.2f}")
    st.success("Model ready" if VECTORIZER_PATH.exists() else "Model not trained")

if "messages" not in st.session_state:
    st.session_state.messages = []

if st.button("Clear conversation"):
    st.session_state.messages = []
    chatbot.clear_history()

st.subheader("Try an example")
examples = [
    "What is a Python list?",
    "Explain inheritance",
    "How do I read a CSV file?",
    "What does lambda mean?",
]
cols = st.columns(len(examples))
for col, example in zip(cols, examples):
    if col.button(example):
        st.session_state.pending_question = example

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Ask a Python programming question")
if "pending_question" in st.session_state:
    question = st.session_state.pop("pending_question")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        response = chatbot.answer(question)
        st.markdown(response["answer"])
        if response["accepted"]:
            record = response["record"]
            st.write(f"**Category:** {record['category']}  •  **Difficulty:** {record['difficulty']}  •  **Similarity:** {response['score']:.3f}")
            if record.get("code_example"):
                st.code(record["code_example"], language="python")
            with st.expander("Answer transparency"):
                st.write(f"**Matched question:** {record['question']}")
                st.write(f"**Source entry ID:** `{record['id']}`")
                st.write(f"**Similarity score:** {response['score']:.4f}")
                st.caption("Similarity is an unsupervised retrieval score, not a calibrated probability.")
                st.write("**Top 3 alternatives:**")
                for match in response["matches"]:
                    alt = match["record"]
                    st.write(f"- {alt['question']} (`{alt['id']}`) — {match['score']:.3f}")
            helpful = st.feedback("thumbs")
            if helpful is not None:
                append_feedback(FEEDBACK_PATH, {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "question": question,
                    "source_id": record["id"],
                    "helpful": helpful == "thumbs" or bool(helpful),
                    "score": response["score"],
                })
                st.success("Feedback saved.")
    st.session_state.messages.append({"role": "assistant", "content": response["answer"]})
