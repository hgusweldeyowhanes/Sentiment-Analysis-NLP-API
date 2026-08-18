from rest_framework import serializers

from django.conf import settings


class AnalyzeSerializer(serializers.Serializer):
    text = serializers.CharField(trim_whitespace=True, allow_blank=False)

    def validate_text(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Text cannot be empty.")
        limit = settings.SENTIMENT_MAX_CHARS
        if len(cleaned) > limit:
            raise serializers.ValidationError(f"Text must be at most {limit} characters.")
        return cleaned


class BatchAnalyzeSerializer(serializers.Serializer):
    texts = serializers.ListField(
        child=serializers.CharField(trim_whitespace=True, allow_blank=False),
        allow_empty=False,
    )

    def validate_texts(self, value: list[str]) -> list[str]:
        cleaned = [item.strip() for item in value if item and item.strip()]
        if not cleaned:
            raise serializers.ValidationError("Provide at least one non-empty text.")
        limit = settings.SENTIMENT_MAX_BATCH
        if len(cleaned) > limit:
            raise serializers.ValidationError(f"Batch size must be at most {limit}.")
        char_limit = settings.SENTIMENT_MAX_CHARS
        for item in cleaned:
            if len(item) > char_limit:
                raise serializers.ValidationError(
                    f"Each text must be at most {char_limit} characters."
                )
        return cleaned
