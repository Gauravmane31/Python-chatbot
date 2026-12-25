FALLBACK_MESSAGE = (
    "I couldn't find a sufficiently relevant answer in my Python knowledge base. "
    "Please try rephrasing your question or ask a Python-related question."
)


class Chatbot:
    def __init__(self, retriever):
        self.retriever = retriever
        self.history = []

    def answer(self, question: str) -> dict:
        if not isinstance(question, str) or not question.strip():
            response = {"accepted": False, "answer": "Please enter a Python programming question."}
        else:
            result = self.retriever.retrieve(question)
            if not result["accepted"]:
                response = {"accepted": False, "answer": FALLBACK_MESSAGE, "matches": result["matches"]}
            else:
                best = result["matches"][0]
                record = best["record"]
                response = {
                    "accepted": True,
                    "answer": record["answer"],
                    "score": best["score"],
                    "record": record,
                    "matches": result["matches"],
                }
        self.history.append({"question": question, "response": response})
        return response

    def clear_history(self):
        self.history.clear()
