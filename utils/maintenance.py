from apscheduler.schedulers.asyncio import AsyncIOScheduler
import shutil
import os
import time
from playback.player import player
from bot.assistant_manager import assistant_manager

scheduler = AsyncIOScheduler()

async def backup_db():
    timestamp = int(time.time())
    shutil.make_archive(f"backups/db_{timestamp}", 'zip', "db/")
    print(f"Database backed up to backups/db_{timestamp}.zip")

async def auto_leave_empty_vcs():
    for chat_id, call in list(player.call_clients.items()):
        try:
            assistant = getattr(player, f"assistant_{chat_id}", None)
            if not assistant:
                continue

            # Check participants
            participants = []
            async for p in assistant.get_chat_members(chat_id, filter="participants"):
                participants.append(p)

            # If only assistant is there (or no one else)
            if len(participants) <= 1:
                await call.leave_call(chat_id)
                assistant_manager.decrement_load(assistant)
                setattr(player, f"assistant_{chat_id}", None)
                del player.call_clients[chat_id]
        except Exception as e:
            print(f"Auto-leave error for {chat_id}: {e}")

scheduler.add_job(backup_db, "interval", minutes=30)
scheduler.add_job(auto_leave_empty_vcs, "interval", minutes=1)

async def start_scheduler():
    scheduler.start()
