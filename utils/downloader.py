import asyncio
import os
import yt_dlp
from typing import Dict, Any, Optional
from .cookie_manager import cookie_manager

class Downloader:
    def __init__(self):
        pass

    async def extract_info(self, query: str, video: bool = False) -> Optional[Dict[str, Any]]:
        cookie_file = cookie_manager.get_random_cookie()

        opts = {
            "format": "bestaudio/best",
            "quiet": True,
            "no_warnings": True,
            "nocheckcertificate": True,
        }
        if video:
            opts["format"] = "bestvideo[height<=720]+bestaudio/best[height<=720]"

        if cookie_file:
            opts["cookiefile"] = cookie_file

        def _extract():
            with yt_dlp.YoutubeDL(opts) as ydl:
                try:
                    # Check if it's a URL
                    if not query.startswith(("http://", "https://")):
                        search_query = f"ytsearch:{query}"
                        info = ydl.extract_info(search_query, download=False)
                        if info and "entries" in info and len(info["entries"]) > 0:
                            return info["entries"][0]
                    else:
                        return ydl.extract_info(query, download=False)
                except Exception as e:
                    print(f"yt-dlp error: {e}")
                    return None
            return None

        return await asyncio.to_thread(_extract)

downloader = Downloader()
