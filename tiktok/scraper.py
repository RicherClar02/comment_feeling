import asyncio
import logging
from typing import Optional
from TikTokApi import TikTokApi

logger = logging.getLogger(__name__)


async def fetch_video_comments(video_id: str, max_comments: int = 100) -> list[dict]:
    """
    Obtiene comentarios de un video de TikTok.
    Retorna lista de dicts con: text, username, likes_count, comment_id
    """
    comments = []

    try:
        async with TikTokApi() as api:
            await api.create_sessions(
                ms_tokens=None,       # sin token intenta como guest
                num_sessions=1,
                sleep_after=3,
                browser="chromium",
            )

            video = api.video(id=video_id)

            async for comment in video.comments(count=max_comments):
                comments.append({
                    'tiktok_comment_id': str(comment.id),
                    'username': comment.author.username if comment.author else 'unknown',
                    'text': comment.text or '',
                    'likes_count': comment.likes_count or 0,
                })

            logger.info(f"Obtenidos {len(comments)} comentarios del video {video_id}")

    except Exception as e:
        logger.error(f"Error scrapeando video {video_id}: {e}")
        raise

    return comments


def fetch_video_comments_sync(video_id: str, max_comments: int = 100) -> list[dict]:
    """Wrapper síncrono para llamar desde Django."""
    return asyncio.run(fetch_video_comments(video_id, max_comments))