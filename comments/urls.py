from rest_framework.routers import DefaultRouter
from .views import TikTokSourceViewSet, CommentViewSet, AnalysisSessionViewSet

router = DefaultRouter()
router.register('sources', TikTokSourceViewSet)
router.register('comments', CommentViewSet)
router.register('sessions', AnalysisSessionViewSet)

urlpatterns = router.urls