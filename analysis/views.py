from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .metrics import get_global_metrics, get_source_metrics
from .pipeline import process_single_comment
from comments.models import TikTokSource, Comment
from comments.serializers import CommentSerializer


class GlobalMetricsView(APIView):
    def get(self, request):
        return Response(get_global_metrics())


class SourceMetricsView(APIView):
    def get(self, request, source_id):
        try:
            source = TikTokSource.objects.get(pk=source_id)
        except TikTokSource.DoesNotExist:
            return Response({'error': 'Fuente no encontrada'}, status=404)
        return Response(get_source_metrics(source))


class AnalyzeSingleView(APIView):
    """Analiza un texto suelto sin guardarlo (para probar el modelo)."""
    def post(self, request):
        text = request.data.get('text', '')
        if not text:
            return Response({'error': 'Campo text requerido'}, status=400)

        from .sentiment_analyzer import analyzer
        result = analyzer.analyze(text)
        return Response(result)