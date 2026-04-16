from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Comment, TikTokSource, AnalysisSession
from .serializers import CommentSerializer, TikTokSourceSerializer, AnalysisSessionSerializer


class TikTokSourceViewSet(viewsets.ModelViewSet):
    queryset = TikTokSource.objects.all()
    serializer_class = TikTokSourceSerializer

    @action(detail=True, methods=['post'])
    def analyze(self, request, pk=None):
        """Dispara el análisis de una fuente (video o live)"""
        source = self.get_object()
        from tiktok.tasks import scrape_and_analyze
        scrape_and_analyze.delay(source.id)
        return Response({'message': f'Análisis iniciado para {source.url}'})

    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        """Métricas de una fuente específica"""
        source = self.get_object()
        from dashboard.services import get_source_stats
        return Response(get_source_stats(source))


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        source_id = self.request.query_params.get('source')
        sentiment = self.request.query_params.get('sentiment')
        if source_id:
            qs = qs.filter(source_id=source_id)
        if sentiment:
            qs = qs.filter(sentiment=sentiment)
        return qs


class AnalysisSessionViewSet(viewsets.ModelViewSet):
    queryset = AnalysisSession.objects.all()
    serializer_class = AnalysisSessionSerializer