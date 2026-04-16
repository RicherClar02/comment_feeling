from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from comments.models import TikTokSource
from comments.serializers import TikTokSourceSerializer
from .extractor import extract_video_id, extract_username, is_live_url


class StartAnalysisView(APIView):
    """
    POST /api/tiktok/analyze/
    body: { "url": "https://tiktok.com/@user/video/123" }
    """
    def post(self, request):
        url = request.data.get('url', '').strip()
        if not url:
            return Response({'error': 'URL requerida'}, status=400)

        live = is_live_url(url)
        video_id = extract_video_id(url) if not live else ''
        username = extract_username(url) or ''

        source, created = TikTokSource.objects.get_or_create(
            url=url,
            defaults={
                'video_id': video_id or '',
                'author': username,
                'source_type': 'live' if live else 'video',
            }
        )

        if live:
            return Response({
                'message': f'Fuente live creada. Conéctate via WebSocket a /ws/live/{username}/',
                'source': TikTokSourceSerializer(source).data,
                'websocket_url': f'ws://localhost:8000/ws/live/{username}/',
            })

        # Video: disparar scraping
        from .tasks import scrape_and_analyze
        try:
            result = scrape_and_analyze(source.id)
            return Response({
                'message': 'Análisis completado',
                'source': TikTokSourceSerializer(source).data,
                'result': result,
            })
        except Exception as e:
            return Response({'error': str(e)}, status=500)


class SourceStatusView(APIView):
    """GET /api/tiktok/status/<source_id>/"""
    def get(self, request, source_id):
        try:
            source = TikTokSource.objects.get(pk=source_id)
        except TikTokSource.DoesNotExist:
            return Response({'error': 'No encontrado'}, status=404)

        from analysis.metrics import get_source_metrics
        return Response({
            'source': TikTokSourceSerializer(source).data,
            'metrics': get_source_metrics(source),
        })