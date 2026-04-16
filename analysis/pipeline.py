import time
import logging
from django.utils import timezone
from comments.models import Comment, TikTokSource, AnalysisSession
from .sentiment_analyzer import analyzer

logger = logging.getLogger(__name__)

BATCH_SIZE = 32 


def process_source(source: TikTokSource) -> AnalysisSession:
    """
    Pipeline completo:
    1. Toma todos los comentarios 'pending' de una fuente
    2. Los analiza en batches
    3. Guarda resultados
    4. Retorna la sesión con métricas
    """
    session = AnalysisSession.objects.create(source=source, status='running')
    start_time = time.time()

    try:
        pending_comments = Comment.objects.filter(
            source=source,
            sentiment='pending'
        )
        total = pending_comments.count()
        session.total_comments = total
        session.save()

        if total == 0:
            session.status = 'completed'
            session.processed_comments = 0
            session.processing_time_seconds = 0
            session.finished_at = timezone.now()
            session.save()
            return session

        logger.info(f"Procesando {total} comentarios para fuente {source.id}")

        processed = 0
        # Procesar en batches
        comment_list = list(pending_comments)

        for i in range(0, len(comment_list), BATCH_SIZE):
            batch = comment_list[i:i + BATCH_SIZE]
            texts = [c.text for c in batch]

            results = analyzer.analyze_batch(texts)

            # Guardar resultados con bulk_update
            for comment, result in zip(batch, results):
                comment.sentiment       = result['sentiment']
                comment.sentiment_score = result['score']
                comment.positive_score  = result['positive']
                comment.negative_score  = result['negative']
                comment.neutral_score   = result['neutral']
                comment.analyzed_at     = timezone.now()

            Comment.objects.bulk_update(
                batch,
                ['sentiment', 'sentiment_score', 'positive_score',
                 'negative_score', 'neutral_score', 'analyzed_at']
            )

            processed += len(batch)
            session.processed_comments = processed
            session.save()

            logger.info(f"  Progreso: {processed}/{total}")

        elapsed = time.time() - start_time
        session.status = 'completed'
        session.processing_time_seconds = round(elapsed, 2)
        session.finished_at = timezone.now()
        session.save()

        logger.info(f"Pipeline completado en {elapsed:.2f}s")
        return session

    except Exception as e:
        logger.error(f"Error en pipeline: {e}")
        session.status = 'failed'
        session.finished_at = timezone.now()
        session.save()
        raise


def process_single_comment(comment: Comment) -> Comment:
    """
    Analiza un único comentario (para lives en tiempo real).
    """
    result = analyzer.analyze(comment.text)
    comment.sentiment       = result['sentiment']
    comment.sentiment_score = result['score']
    comment.positive_score  = result['positive']
    comment.negative_score  = result['negative']
    comment.neutral_score   = result['neutral']
    comment.analyzed_at     = timezone.now()
    comment.save()
    return comment