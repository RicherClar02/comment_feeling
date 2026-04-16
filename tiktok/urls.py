from django.urls import path
from .views import StartAnalysisView, SourceStatusView

urlpatterns = [
    path('analyze/', StartAnalysisView.as_view()),
    path('status/<int:source_id>/', SourceStatusView.as_view()),
]