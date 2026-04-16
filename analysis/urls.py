from django.urls import path
from .views import GlobalMetricsView, SourceMetricsView, AnalyzeSingleView

urlpatterns = [
    path('metrics/', GlobalMetricsView.as_view()),
    path('metrics/<int:source_id>/', SourceMetricsView.as_view()),
    path('analyze/', AnalyzeSingleView.as_view()),
]
