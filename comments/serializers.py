from rest_framework import serializers
from .models import Comment, TikTokSource, AnalysisSession


class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = '__all__'


class TikTokSourceSerializer(serializers.ModelSerializer):
    total_comments = serializers.SerializerMethodField()
    sentiment_distribution = serializers.SerializerMethodField()

    class Meta:
        model = TikTokSource
        fields = '__all__'

    def get_total_comments(self, obj):
        return obj.comments.count()

    def get_sentiment_distribution(self, obj):
        from django.db.models import Count
        dist = obj.comments.exclude(sentiment='pending').values('sentiment').annotate(count=Count('id'))
        return {item['sentiment']: item['count'] for item in dist}


class AnalysisSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalysisSession
        fields = '__all__'