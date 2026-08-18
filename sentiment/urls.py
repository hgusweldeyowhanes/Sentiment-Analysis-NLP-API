from django.urls import path

from sentiment.views import AnalyzeView, BatchAnalyzeView, CatalogView, HealthView

urlpatterns = [
    path("", CatalogView.as_view(), name="catalog"),
    path("health/", HealthView.as_view(), name="health"),
    path("analyze/", AnalyzeView.as_view(), name="analyze"),
    path("analyze/batch/", BatchAnalyzeView.as_view(), name="analyze-batch"),
]
