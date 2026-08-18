from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

from sentiment.engine import SentimentEngineError


def api_exception_handler(exc, context):
    if isinstance(exc, SentimentEngineError):
        return Response(
            {"detail": str(exc), "code": "model_unavailable"},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return exception_handler(exc, context)
