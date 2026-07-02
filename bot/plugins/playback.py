from pyrogram import Client, filters
from pyrogram.types import Message
from utils.downloader import downloader
from playback.player import player
from playback.queue_manager import queue_manager
from bot.assistant_manager import assistant_manager
from db.core import JSONDatabase
import hashlib

cache_db = JSONDatabase("db/cache.json")

@Client.on_message(filters.command(["play", "vplay"]) & (filters.group | filters.channel))
async def play_handler(client: Client, message: Message):
    query = " ".join(message.command[1:])
    if not query:
        return await message.reply("Please provide a song name or URL.")

    is_video = message.command[0] == "vplay"
    m = await message.reply("Searching...")

    # Cache lookup
    query_hash = hashlib.md5(f"{query}_{is_video}".encode()).hexdigest()
    cached_data = await cache_db.get(query_hash)

    import time
    if cached_data and (time.time() - cached_data.get("time", 0) < 7200): # 2 hours
        track = cached_data
    else:
        info = await downloader.extract_info(query, video=is_video)
        if not info:
            return await m.edit("Could not find the requested track.")

        track = {
            "title": info.get("title"),
            "url": info.get("url"),
            "thumbnail": info.get("thumbnail"),
            "is_video": is_video,
            "time": time.time()
        }
        await cache_db.set(query_hash, track)

    chat_id = message.chat.id
    current = queue_manager.get_current(chat_id)

    if current:
        queue_manager.add(chat_id, track)
        await m.edit(f"Added to queue: **{track['title']}**")
    else:
        assistant = assistant_manager.get_least_loaded()
        queue_manager.add(chat_id, track)

        # Stats update
        stats_db = JSONDatabase("db/stats.json")
        play_count = await stats_db.get("total_plays", 0)
        await stats_db.set("total_plays", play_count + 1)

        # Store assistant client for this chat for player to use
        setattr(player, f"assistant_{chat_id}", assistant)

        try:
            await player.play_track(chat_id, assistant, track)
            assistant_manager.increment_load(assistant)
            await m.edit(f"Now playing: **{track['title']}**")
        except Exception as e:
            await m.edit(f"Error: {e}")
            queue_manager.clear(chat_id)

@Client.on_message(filters.command(["skip", "next"]) & (filters.group | filters.channel))
async def skip_handler(client: Client, message: Message):
    chat_id = message.chat.id
    await player.play_next(chat_id)
    await message.reply("Skipped!")

@Client.on_message(filters.command("stop") & (filters.group | filters.channel))
async def stop_handler(client: Client, message: Message):
    chat_id = message.chat.id
    queue_manager.clear(chat_id)
    call = player.call_clients.get(chat_id)
    if call:
        try:
            await call.leave_call(chat_id)
        except:
            pass
        assistant = getattr(player, f"assistant_{chat_id}", None)
        if assistant:
            assistant_manager.decrement_load(assistant)
            setattr(player, f"assistant_{chat_id}", None)
        del player.call_clients[chat_id]
    await message.reply("Stopped and queue cleared.")

@Client.on_message(filters.command("pause") & (filters.group | filters.channel))
async def pause_handler(client: Client, message: Message):
    chat_id = message.chat.id
    call = player.call_clients.get(chat_id)
    if call:
        await call.pause_stream(chat_id)
        await message.reply("Paused.")

@Client.on_message(filters.command("resume") & (filters.group | filters.channel))
async def resume_handler(client: Client, message: Message):
    chat_id = message.chat.id
    call = player.call_clients.get(chat_id)
    if call:
        await call.resume_stream(chat_id)
        await message.reply("Resumed.")
