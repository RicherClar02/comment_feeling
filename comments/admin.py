from django.contrib import admin
from .models import Comment, TikTokSource, AnalysisSession

@admin.register(TikTokSource)
class TikTokSourceAdmin(admin.ModelAdmin):
    list_display = ['url', 'source_type', 'author', 'created_at', 'is_active']

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['username', 'text', 'sentiment', 'sentiment_score', 'created_at']
    list_filter = ['sentiment', 'is_live']
    search_fields = ['text', 'username']

@admin.register(AnalysisSession)
class AnalysisSessionAdmin(admin.ModelAdmin):
    list_display = ['source', 'status', 'total_comments', 'processed_comments', 'started_at']