import asyncio
from pyrogram import Client
from db.core import JSONDatabase
from typing import Dict

class CloneManager:
    def __init__(self, api_id: int, api_hash: str):
        self.api_id = api_id
        self.api_hash = api_hash
        self.clones: Dict[int, Client] = {}

    async def start_clone(self, bot_token: str):
        temp_client = Client("temp", api_id=self.api_id, api_hash=self.api_hash, bot_token=bot_token, in_memory=True)
        await temp_client.start()
        me = await temp_client.get_me()
        bot_id = me.id
        await temp_client.stop()

        if bot_id in self.clones:
            return self.clones[bot_id], False

        client = Client(
            name=f"db/clones/{bot_id}",
            api_id=self.api_id,
            api_hash=self.api_hash,
            bot_token=bot_token,
            plugins=dict(root="bot/plugins")
        )

        # Ensure clone database exists
        db = JSONDatabase.get_clone_db(bot_id)
        await db.set("bot_info", {
            "id": me.id,
            "username": me.username,
            "name": me.first_name,
            "token": bot_token
        })

        await client.start()
        self.clones[bot_id] = client
        return client, True

    async def stop_clone(self, bot_id: int):
        if bot_id in self.clones:
            await self.clones[bot_id].stop()
            del self.clones[bot_id]
            return True
        return False

# In a real app, API_ID and API_HASH should come from environment variables.
clone_manager = CloneManager(api_id=12345, api_hash="abcdef")
