from django.conf import settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from sentiment.engine import get_engine
from sentiment.serializers import AnalyzeSerializer, BatchAnalyzeSerializer


class CatalogView(APIView):
    def get(self, request):
        return Response(
            {
                "name": "Sentiment Analysis NLP API",
                "version": "v1",
                "labels": ["negative", "neutral", "positive"],
                "model": settings.SENTIMENT_MODEL,
                "endpoints": {
                    "analyze": {"method": "POST", "path": "/api/v1/analyze/"},
                    "batch": {"method": "POST", "path": "/api/v1/analyze/batch/"},
                    "health": {"method": "GET", "path": "/api/v1/health/"},
                },
            }
        )


class HealthView(APIView):
    def get(self, request):
        engine = get_engine()
        return Response(
            {
                "status": "ok",
                "model": engine.model_name,
                "device": str(engine.device),
                "loaded": engine.loaded,
            }
        )


class AnalyzeView(APIView):
    def post(self, request):
        serializer = AnalyzeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        engine = get_engine()
        result = engine.predict(serializer.validated_data["text"])
        return Response(
            {
                "text": serializer.validated_data["text"],
                **result,
                "model": engine.model_name,
            },
            status=status.HTTP_200_OK,
        )


class BatchAnalyzeView(APIView):
    def post(self, request):
        serializer = BatchAnalyzeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        engine = get_engine()
        texts = serializer.validated_data["texts"]
        results = engine.predict_many(texts)
        payload = [
            {"text": text, **result, "model": engine.model_name}
            for text, result in zip(texts, results)
        ]
        return Response({"count": len(payload), "results": payload})
