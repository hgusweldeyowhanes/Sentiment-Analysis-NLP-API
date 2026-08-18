# Sentiment Analysis NLP API

REST API that classifies text as **positive**, **negative**, or **neutral** using a Hugging Face transformer on **PyTorch**, served with **Django REST Framework**.

This is a working demo for a portfolio: real model inference, JSON API, and a small try-it page. It is not a production moderation platform (no auth, no audit trail).

## What you get

| Method | Path | Body |
|---|---|---|
| GET | `/` | Demo UI |
| GET | `/api/v1/` | Endpoint catalog |
| GET | `/api/v1/health/` | Process + model status |
| POST | `/api/v1/analyze/` | `{ "text": "..." }` |
| POST | `/api/v1/analyze/batch/` | `{ "texts": ["...", "..."] }` |

Response:

```json
{
  "text": "The new release is slow and the docs are confusing.",
  "label": "negative",
  "confidence": 0.91,
  "scores": {
    "negative": 0.91,
    "neutral": 0.07,
    "positive": 0.02
  },
  "model": "cardiffnlp/twitter-roberta-base-sentiment-latest"
}
```

Default model: [`cardiffnlp/twitter-roberta-base-sentiment-latest`](https://huggingface.co/cardiffnlp/twitter-roberta-base-sentiment-latest) (3-class RoBERTa). Override with `SENTIMENT_MODEL`.

## Run locally

Python 3.11 or 3.12 recommended. First install downloads PyTorch and the transformer weights (several hundred MB).

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py warmup_model
python manage.py runserver
```

Open http://127.0.0.1:8000

```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/analyze/ \
  -H "Content-Type: application/json" \
  -d "{\"text\": \"I absolutely love this product.\"}"
```

Batch (max 16 texts, 4000 characters each):

```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/analyze/batch/ \
  -H "Content-Type: application/json" \
  -d "{\"texts\": [\"I love this\", \"The package arrived on Tuesday.\"]}"
```

## Tests

```bash
pytest
```

API tests mock the transformer so CI does not download weights.

## Deploy

See [DEPLOYMENT.md](DEPLOYMENT.md) for Render. The API needs enough RAM for PyTorch (about 2 GB). Free Render instances will usually run out of memory.
