from django.db import models


class TikTokSource(models.Model):
    """Video o Live de TikTok del que se extraen comentarios"""
    SOURCE_TYPES = [
        ('video', 'Video'),
        ('live', 'Live'),
    ]

    url = models.URLField(unique=True)
    video_id = models.CharField(max_length=100, blank=True)
    author = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    source_type = models.CharField(max_length=10, choices=SOURCE_TYPES, default='video')
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)  # para lives: si está conectado

    def __str__(self):
        return f"[{self.source_type}] {self.url}"


class Comment(models.Model):
    """Comentario individual con su análisis de sentimiento"""
    SENTIMENT_CHOICES = [
        ('positive', 'Positivo'),
        ('negative', 'Negativo'),
        ('neutral', 'Neutral'),
        ('pending', 'Pendiente'),
    ]

    source = models.ForeignKey(
        TikTokSource,
        on_delete=models.CASCADE,
        related_name='comments',
        null=True, blank=True
    )
    tiktok_comment_id = models.CharField(max_length=100, blank=True)
    username = models.CharField(max_length=100, blank=True)
    text = models.TextField()
    likes_count = models.IntegerField(default=0)

    # Sentimiento
    sentiment = models.CharField(max_length=10, choices=SENTIMENT_CHOICES, default='pending')
    sentiment_score = models.FloatField(null=True, blank=True)  # confianza del modelo (0-1)
    positive_score = models.FloatField(null=True, blank=True)
    negative_score = models.FloatField(null=True, blank=True)
    neutral_score = models.FloatField(null=True, blank=True)

    # Meta
    created_at = models.DateTimeField(auto_now_add=True)
    analyzed_at = models.DateTimeField(null=True, blank=True)
    is_live = models.BooleanField(default=False)  # si vino de un live

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['sentiment']),
            models.Index(fields=['source', 'sentiment']),
        ]

    def __str__(self):
        return f"{self.username}: {self.text[:50]} [{self.sentiment}]"


class AnalysisSession(models.Model):
    """Registro de cada vez que se procesa una fuente"""
    STATUS_CHOICES = [
        ('running', 'En proceso'),
        ('completed', 'Completado'),
        ('failed', 'Fallido'),
    ]

    source = models.ForeignKey(TikTokSource, on_delete=models.CASCADE, related_name='sessions')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='running')
    total_comments = models.IntegerField(default=0)
    processed_comments = models.IntegerField(default=0)
    processing_time_seconds = models.FloatField(null=True, blank=True)
    accuracy = models.FloatField(null=True, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Session {self.id} - {self.source} [{self.status}]"