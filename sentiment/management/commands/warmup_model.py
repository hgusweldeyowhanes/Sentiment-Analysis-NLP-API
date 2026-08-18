from django.core.management.base import BaseCommand

from sentiment.engine import get_engine


class Command(BaseCommand):
    help = "Download and load the transformer sentiment model."

    def handle(self, *args, **options):
        engine = get_engine()
        engine.load()
        self.stdout.write(
            self.style.SUCCESS(f"Loaded {engine.model_name} on {engine.device}")
        )
