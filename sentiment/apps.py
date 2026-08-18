from django.apps import AppConfig


class SentimentConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "sentiment"
    verbose_name = "Sentiment Analysis"

    def ready(self):
        from django.conf import settings

        if not getattr(settings, "SENTIMENT_WARMUP", False):
            return
        from sentiment.engine import get_engine

        get_engine().load()
