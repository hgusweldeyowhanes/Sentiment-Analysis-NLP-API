import pytest

from sentiment.engine import SentimentEngine


@pytest.fixture
def fake_engine(monkeypatch):
    class FakeEngine(SentimentEngine):
        def __init__(self):
            self.model_name = "fake-transformer"
            self.device = "cpu"
            self.model = object()
            self.tokenizer = object()
            self.id2label = {0: "negative", 1: "neutral", 2: "positive"}

        def load(self):
            return None

        def predict(self, text: str) -> dict:
            return self.predict_many([text])[0]

        def predict_many(self, texts):
            results = []
            for text in texts:
                lowered = text.lower()
                if any(word in lowered for word in ("love", "great", "excellent")):
                    scores = {"negative": 0.02, "neutral": 0.08, "positive": 0.9}
                elif any(word in lowered for word in ("hate", "slow", "terrible", "confusing")):
                    scores = {"negative": 0.88, "neutral": 0.09, "positive": 0.03}
                else:
                    scores = {"negative": 0.1, "neutral": 0.8, "positive": 0.1}
                label = max(scores, key=scores.get)
                results.append({"label": label, "confidence": scores[label], "scores": scores})
            return results

    engine = FakeEngine()
    monkeypatch.setattr("sentiment.views.get_engine", lambda: engine)
    monkeypatch.setattr("sentiment.engine.get_engine", lambda: engine)
    return engine
