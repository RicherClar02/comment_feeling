import asyncio
import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from TikTokLive import TikTokLiveClient
from TikTokLive.events import ConnectEvent, CommentEvent, DisconnectEvent

logger = logging.getLogger(__name__)


class LiveSentimentConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer que:
    1. Se conecta al live de TikTok
    2. Recibe comentarios en tiempo real
    3. Los analiza con NLP
    4. Los envía al frontend via WebSocket
    """

    async def connect(self):
        self.username = self.scope['url_route']['kwargs']['username']
        self.room_group = f"live_{self.username}"
        self.tiktok_client = None
        self.is_running = False

        await self.channel_layer.group_add(self.room_group, self.channel_name)
        await self.accept()

        await self.send_status("connected", f"Conectado. Iniciando live de @{self.username}...")
        asyncio.create_task(self.start_live_listener())

    async def disconnect(self, close_code):
        self.is_running = False
        if self.tiktok_client:
            try:
                await self.tiktok_client.disconnect()
            except Exception:
                pass
        await self.channel_layer.group_discard(self.room_group, self.channel_name)

    async def start_live_listener(self):
        """Conecta al live y escucha comentarios."""
        from analysis.sentiment_analyzer import analyzer
        from comments.models import TikTokSource, Comment
        from django.utils import timezone

        try:
            client = TikTokLiveClient(unique_id=f"@{self.username}")
            self.tiktok_client = client
            self.is_running = True

            @client.on(ConnectEvent)
            async def on_connect(event: ConnectEvent):
                await self.send_status("live_connected", f"Live de @{self.username} conectado!")

            @client.on(CommentEvent)
            async def on_comment(event: CommentEvent):
                if not self.is_running:
                    return

                text = event.comment or ""
                username = event.user.nickname if event.user else "unknown"

                # Analizar sentimiento (ejecutar en thread para no bloquear)
                loop = asyncio.get_event_loop()
                result = await loop.run_in_executor(
                    None, analyzer.analyze, text
                )

                # Guardar en DB
                source = await self._get_or_create_source(self.username)
                await self._save_comment(source, username, text, result)

                # Enviar al frontend
                await self.send(text_data=json.dumps({
                    'type': 'comment',
                    'username': username,
                    'text': text,
                    'sentiment': result['sentiment'],
                    'score': round(result['score'], 3),
                    'positive': round(result['positive'], 3),
                    'negative': round(result['negative'], 3),
                    'neutral': round(result['neutral'], 3),
                }))

            @client.on(DisconnectEvent)
            async def on_disconnect(event: DisconnectEvent):
                await self.send_status("disconnected", "Live terminado o desconectado.")

            await client.connect()

        except Exception as e:
            logger.error(f"Error en live listener: {e}")
            await self.send_status("error", f"Error conectando al live: {str(e)}")

    async def _get_or_create_source(self, username: str):
        from comments.models import TikTokSource
        from asgiref.sync import sync_to_async

        @sync_to_async
        def _get():
            source, _ = TikTokSource.objects.get_or_create(
                url=f"https://www.tiktok.com/@{username}/live",
                defaults={
                    'author': username,
                    'source_type': 'live',
                    'video_id': username,
                }
            )
            return source
        return await _get()

    async def _save_comment(self, source, username, text, result):
        from comments.models import Comment
        from asgiref.sync import sync_to_async
        from django.utils import timezone

        @sync_to_async
        def _save():
            Comment.objects.create(
                source=source,
                username=username,
                text=text,
                sentiment=result['sentiment'],
                sentiment_score=result['score'],
                positive_score=result['positive'],
                negative_score=result['negative'],
                neutral_score=result['neutral'],
                analyzed_at=timezone.now(),
                is_live=True,
            )
        await _save()

    async def send_status(self, status: str, message: str):
        import json
        await self.send(text_data=json.dumps({
            'type': 'status',
            'status': status,
            'message': message,
        }))