import logging
import time
from django.utils import timezone

logger = logging.getLogger(__name__)


def scrape_and_analyze(source_id: int):
    """
    Task principal:
    1. Obtiene comentarios de TikTok
    2. Los guarda en DB
    3. Corre el pipeline de análisis
    """
    from comments.models import TikTokSource, Comment, AnalysisSession
    from analysis.pipeline import process_source
    from .scraper import fetch_video_comments_sync
    from .extractor import extract_video_id

    try:
        source = TikTokSource.objects.get(pk=source_id)
        logger.info(f"Iniciando scraping para: {source.url}")

        video_id = source.video_id or extract_video_id(source.url)
        if not video_id:
            raise ValueError(f"No se pudo extraer video_id de {source.url}")

        # 1. Scraping
        raw_comments = fetch_video_comments_sync(video_id, max_comments=200)
        logger.info(f"Scraping completado: {len(raw_comments)} comentarios")

        # 2. Guardar en DB (solo los nuevos)
        existing_ids = set(
            Comment.objects.filter(source=source)
            .values_list('tiktok_comment_id', flat=True)
        )

        new_comments = []
        for c in raw_comments:
            if c['tiktok_comment_id'] not in existing_ids:
                new_comments.append(Comment(
                    source=source,
                    tiktok_comment_id=c['tiktok_comment_id'],
                    username=c['username'],
                    text=c['text'],
                    likes_count=c['likes_count'],
                    sentiment='pending',
                ))

        if new_comments:
            Comment.objects.bulk_create(new_comments)
            logger.info(f"Guardados {len(new_comments)} nuevos comentarios")

        # 3. Análisis NLP
        session = process_source(source)
        return {
            'session_id': session.id,
            'total': session.total_comments,
            'processed': session.processed_comments,
            'time': session.processing_time_seconds,
        }

    except Exception as e:
        logger.error(f"Error en scrape_and_analyze: {e}")
        raise