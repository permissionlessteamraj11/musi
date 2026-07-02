from pyrogram import Client, filters
from pyrogram.types import Message
from bot.clone_manager import clone_manager
from db.core import JSONDatabase
import os
import asyncio
from config import OWNER_ID

@Client.on_message(filters.command("stats") & filters.user(OWNER_ID))
async def stats_handler(client: Client, message: Message):
    total_clones = len(clone_manager.clones)
    text = f"**Master Dashboard**\n\n"
    text += f"Total Clones: {total_clones}\n"

    for bot_id, bot_client in clone_manager.clones.items():
        me = await bot_client.get_me()
        text += f"- @{me.username} (ID: {bot_id})\n"

    await message.reply(text)

@Client.on_message(filters.command("broadcast") & filters.user(OWNER_ID))
async def broadcast_handler(client: Client, message: Message):
    query = " ".join(message.command[1:])
    if not query:
        return await message.reply("Provide a message to broadcast.")

    m = await message.reply("Starting cross-clone broadcast...")

    success = 0
    failed = 0

    async def send_to_users(bot_client, user_ids, message_text):
        nonlocal success, failed
        for user_id in user_ids:
            try:
                await bot_client.send_message(int(user_id), message_text)
                success += 1
                await asyncio.sleep(0.05) # basic flood avoid per clone
            except Exception:
                failed += 1

    tasks = []
    for bot_id, bot_client in clone_manager.clones.items():
        clone_db = JSONDatabase.get_clone_db(bot_id)
        clone_users = await clone_db.get("users", [])
        tasks.append(send_to_users(bot_client, clone_users, query))

    if tasks:
        await asyncio.gather(*tasks)

    await m.edit(f"Broadcast complete.\nSuccess: {success}\nFailed: {failed}")

@Client.on_message(filters.command("maintenance") & filters.user(OWNER_ID))
async def maintenance_handler(client: Client, message: Message):
    global_db = JSONDatabase("db/global.json")
    current = await global_db.get("maintenance", False)
    await global_db.set("maintenance", not current)
    await message.reply(f"Global maintenance mode: {not current}")
