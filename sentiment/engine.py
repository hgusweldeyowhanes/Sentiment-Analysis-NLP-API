"""PyTorch transformer sentiment classifier (positive / negative / neutral)."""

from __future__ import annotations

import logging
import threading
from typing import Iterable

from django.conf import settings

logger = logging.getLogger(__name__)

LABELS = ("negative", "neutral", "positive")

_ALIAS = {
    "label_0": "negative",
    "label_1": "neutral",
    "label_2": "positive",
    "neg": "negative",
    "neu": "neutral",
    "pos": "positive",
    "negative": "negative",
    "neutral": "neutral",
    "positive": "positive",
}


class SentimentEngineError(RuntimeError):
    """Raised when the transformer cannot be loaded or scored."""


def normalize_label(raw: str) -> str:
    key = str(raw).strip().lower().replace(" ", "_")
    if key in _ALIAS:
        return _ALIAS[key]
    if "star" in key:
        digits = "".join(ch for ch in key if ch.isdigit())
        stars = int(digits) if digits else 3
        if stars <= 2:
            return "negative"
        if stars == 3:
            return "neutral"
        return "positive"
    return "neutral"


class SentimentEngine:
    def __init__(self, model_name: str | None = None):
        self.model_name = model_name or settings.SENTIMENT_MODEL
        self.device = "cpu"
        self.tokenizer = None
        self.model = None
        self.id2label: dict[int, str] = {}
        self._lock = threading.Lock()

    @property
    def loaded(self) -> bool:
        return self.model is not None

    def load(self) -> None:
        if self.loaded:
            return
        with self._lock:
            if self.loaded:
                return
            try:
                import torch
                from transformers import AutoModelForSequenceClassification, AutoTokenizer

                self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
                logger.info("Loading sentiment model %s on %s", self.model_name, self.device)
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
                self.model.to(self.device)
                self.model.eval()
                self.id2label = {
                    int(idx): normalize_label(name)
                    for idx, name in self.model.config.id2label.items()
                }
            except Exception as exc:
                self.tokenizer = None
                self.model = None
                raise SentimentEngineError(
                    f"Could not load transformer '{self.model_name}': {exc}"
                ) from exc

    def predict(self, text: str) -> dict:
        return self.predict_many([text])[0]

    def predict_many(self, texts: Iterable[str]) -> list[dict]:
        import torch

        batch = list(texts)
        if not batch:
            return []
        self.load()
        with torch.inference_mode():
            encoded = self.tokenizer(
                batch,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True,
            )
            encoded = {key: value.to(self.device) for key, value in encoded.items()}
            logits = self.model(**encoded).logits
            probs = torch.softmax(logits, dim=-1)
            rows = probs.tolist()

        results = []
        for row in rows:
            scores = {label: 0.0 for label in LABELS}
            for idx, probability in enumerate(row):
                label = self.id2label.get(idx, normalize_label(str(idx)))
                if label not in scores:
                    label = "neutral"
                scores[label] = round(float(probability), 4)
            winner = max(LABELS, key=lambda name: scores[name])
            results.append(
                {
                    "label": winner,
                    "confidence": round(scores[winner], 4),
                    "scores": scores,
                }
            )
        return results


_engine: SentimentEngine | None = None
_engine_lock = threading.Lock()


def get_engine() -> SentimentEngine:
    global _engine
    if _engine is None:
        with _engine_lock:
            if _engine is None:
                _engine = SentimentEngine()
    return _engine


def reset_engine() -> None:
    global _engine
    _engine = None
