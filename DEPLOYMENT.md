# Deploy on Render

PyTorch + a RoBERTa sentiment model needs **~2 GB RAM**. Use a **Standard** Render web service, not the free 512 MB instance.

## 1. Push to GitHub

```bash
git add -A
git commit -m "Add sentiment analysis NLP API."
git push origin main
```

## 2. Web service

1. [dashboard.render.com](https://dashboard.render.com) → **New + → Web Service**
2. Connect `Sentiment-Analysis-NLP-API`
3. Settings:

| Field | Value |
|---|---|
| Language | Python |
| Branch | `main` |
| Build command | `pip install -r requirements.txt` |
| Start command | `python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 1 --timeout 180` |
| Instance | Standard (2 GB+) |
| Health check | `/api/v1/health/` |

## 3. Environment

```
DEBUG=False
SECRET_KEY=<40+ random characters>
ALLOWED_HOSTS=.onrender.com
ALLOWED_ORIGINS=*
PYTHON_VERSION=3.12.8
SENTIMENT_MODEL=cardiffnlp/twitter-roberta-base-sentiment-latest
SENTIMENT_WARMUP=1
HF_HOME=/tmp/huggingface
```

No database add-on is required (SQLite is enough for this API).

If RAM is tight, switch the model to DistilBERT:

```
SENTIMENT_MODEL=lxyuan/distilbert-base-multilingual-cased-sentiments-student
```

## 4. Test

- `https://YOUR-SERVICE.onrender.com/` — demo page
- `https://YOUR-SERVICE.onrender.com/api/v1/health/`
- `POST https://YOUR-SERVICE.onrender.com/api/v1/analyze/` with `{"text":"I love this"}`

The first boot downloads model weights from Hugging Face and can take a few minutes.
