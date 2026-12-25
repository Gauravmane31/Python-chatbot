from src.chatbot import Chatbot


class StubRetriever:
    def retrieve(self, question, top_k=3):
        if not question.strip():
            return {"accepted": False, "matches": []}
        record = {"id": "x", "category": "Test", "question": "Test question",
                  "answer": "Test answer", "keywords": [], "related_questions": [],
                  "difficulty": "Beginner", "code_example": ""}
        return {"accepted": True, "matches": [{"record": record, "score": 0.9}]}


def test_chatbot_answer_and_history():
    chatbot = Chatbot(StubRetriever())
    result = chatbot.answer("What is Python?")
    assert result["accepted"]
    assert len(chatbot.history) == 1


def test_chatbot_clear_history():
    chatbot = Chatbot(StubRetriever())
    chatbot.answer("What is Python?")
    chatbot.clear_history()
    assert chatbot.history == []
