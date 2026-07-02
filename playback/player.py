import asyncio
from pytgcalls import PyTgCalls
from pytgcalls.types import Update
from pytgcalls.types import MediaStream
from pytgcalls.types import AudioQuality, VideoQuality
from .queue_manager import queue_manager
from bot.assistant_manager import assistant_manager
from typing import Dict

class Player:
    def __init__(self):
        self.call_clients: Dict[int, PyTgCalls] = {} # chat_id -> PyTgCalls client

    async def get_call_client(self, chat_id: int, assistant_client) -> PyTgCalls:
        if chat_id not in self.call_clients:
            call = PyTgCalls(assistant_client)

            @call.on_update()
            async def handler(client, update: Update):
                from pytgcalls.types import StreamAudioEnded, StreamVideoEnded
                if isinstance(update, (StreamAudioEnded, StreamVideoEnded)):
                    await self.play_next(update.chat_id)

            await call.start()
            self.call_clients[chat_id] = call
        return self.call_clients[chat_id]

    async def play_track(self, chat_id: int, assistant_client, track: dict):
        call = await self.get_call_client(chat_id, assistant_client)

        stream_url = track["url"]
        is_video = track.get("is_video", False)

        if is_video:
            stream = MediaStream(
                stream_url,
                audio_parameters=AudioQuality.STUDIO,
                video_parameters=VideoQuality.HD_720P,
            )
        else:
            stream = MediaStream(
                stream_url,
                audio_parameters=AudioQuality.STUDIO,
                video_only=False
            )

        await call.play(chat_id, stream)

    async def play_next(self, chat_id: int):
        track = queue_manager.get_next(chat_id)
        assistant_client = getattr(self, f"assistant_{chat_id}", None)
        if track:
            if assistant_client:
                await self.play_track(chat_id, assistant_client, track)
        else:
            # Nothing left to play
            call = self.call_clients.get(chat_id)
            if call:
                try:
                    await call.leave_call(chat_id)
                except:
                    pass
                if assistant_client:
                    assistant_manager.decrement_load(assistant_client)
                    setattr(self, f"assistant_{chat_id}", None)
                del self.call_clients[chat_id]

player = Player()
