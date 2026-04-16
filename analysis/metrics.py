from django.db.models import Count, Avg, Q
from comments.models import Comment, TikTokSource, AnalysisSession


def get_global_metrics() -> dict:
    """Métricas globales de toda la plataforma."""
    total = Comment.objects.exclude(sentiment='pending').count()
    if total == 0:
        return _empty_metrics()

    dist = (
        Comment.objects
        .exclude(sentiment='pending')
        .values('sentiment')
        .annotate(count=Count('id'))
    )
    distribution = {item['sentiment']: item['count'] for item in dist}

    avg_score = Comment.objects.exclude(sentiment='pending').aggregate(
        avg=Avg('sentiment_score')
    )['avg'] or 0.0

    last_session = AnalysisSession.objects.filter(
        status='completed'
    ).order_by('-finished_at').first()

    return {
        'total_comments': total,
        'distribution': distribution,
        'distribution_pct': _to_percentage(distribution, total),
        'avg_confidence': round(avg_score, 4),
        'total_sources': TikTokSource.objects.count(),
        'last_processing_time': (
            last_session.processing_time_seconds if last_session else None
        ),
    }


def get_source_metrics(source: TikTokSource) -> dict:
    """Métricas para una fuente específica."""
    comments = Comment.objects.filter(source=source).exclude(sentiment='pending')
    total = comments.count()

    if total == 0:
        return _empty_metrics()

    dist = comments.values('sentiment').annotate(count=Count('id'))
    distribution = {item['sentiment']: item['count'] for item in dist}

    avg_score = comments.aggregate(avg=Avg('sentiment_score'))['avg'] or 0.0

    last_session = AnalysisSession.objects.filter(
        source=source, status='completed'
    ).order_by('-finished_at').first()

    return {
        'total_comments': total,
        'pending_comments': Comment.objects.filter(source=source, sentiment='pending').count(),
        'distribution': distribution,
        'distribution_pct': _to_percentage(distribution, total),
        'avg_confidence': round(avg_score, 4),
        'last_processing_time': (
            last_session.processing_time_seconds if last_session else None
        ),
        'source_type': source.source_type,
        'is_live': source.is_active and source.source_type == 'live',
    }


def _to_percentage(distribution: dict, total: int) -> dict:
    if total == 0:
        return {}
    return {
        k: round((v / total) * 100, 2)
        for k, v in distribution.items()
    }


def _empty_metrics() -> dict:
    return {
        'total_comments': 0,
        'distribution': {},
        'distribution_pct': {},
        'avg_confidence': 0.0,
    }