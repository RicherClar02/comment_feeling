import re
import logging
import asyncio
from typing import Optional

logger = logging.getLogger(__name__)


def extract_video_id(url: str) -> Optional[str]:
    """
    Extrae el video_id de una URL de TikTok.
    Soporta:
      https://www.tiktok.com/@usuario/video/1234567890
      https://vm.tiktok.com/XXXXXX/  (short links)
    """
    patterns = [
        r'/video/(\d+)',
        r'tiktok\.com/.*?/(\d{15,20})',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def extract_username(url: str) -> Optional[str]:
    """Extrae el @username de una URL de TikTok."""
    match = re.search(r'tiktok\.com/@([^/?]+)', url)
    return match.group(1) if match else None


def is_live_url(url: str) -> bool:
    """Detecta si la URL es de un live."""
    return '/live' in url or 'live' in url.lower()