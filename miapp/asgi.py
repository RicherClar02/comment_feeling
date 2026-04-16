import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.urls import path
from tiktok.live_consumer import LiveSentimentConsumer

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'miapp.settings')

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter([
            path("ws/live/<str:username>/", LiveSentimentConsumer.as_asgi()),
        ])
    ),
})