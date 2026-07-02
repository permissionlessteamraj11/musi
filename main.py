import asyncio
import os
from pyrogram import Client, idle
from config import API_ID, API_HASH, BOT_TOKEN, ASSISTANT_SESSIONS
from bot.clone_manager import clone_manager
from bot.assistant_manager import assistant_manager
from utils.maintenance import start_scheduler
from db.core import JSONDatabase

async def main():
    # 1. Initialize Master Bot
    master_bot = Client(
        "master_bot",
        api_id=API_ID,
        api_hash=API_HASH,
        bot_token=BOT_TOKEN,
        plugins=dict(root="bot/plugins")
    )

    # 2. Initialize Assistants
    for i, session in enumerate(ASSISTANT_SESSIONS):
        if session:
            await assistant_manager.add_assistant(API_ID, API_HASH, session)
            print(f"Assistant {i} started.")

    # 3. Start Scheduler
    await start_scheduler()
    print("Maintenance scheduler started.")

    # 4. Start Master Bot
    await master_bot.start()
    print("Master bot started.")

    # 5. Load and Start Clones from DB
    clones_dir = "db/clones"
    if os.path.exists(clones_dir):
        for filename in os.listdir(clones_dir):
            if filename.endswith(".json"):
                bot_id = filename.split(".")[0]
                try:
                    db = JSONDatabase.get_clone_db(bot_id)
                    info = await db.get("bot_info")
                    if info and "token" in info:
                        await clone_manager.start_clone(info["token"])
                        print(f"Clone @{info['username']} restarted.")
                except Exception as e:
                    print(f"Failed to restart clone {bot_id}: {e}")

    print("System initialization complete.")
    await idle()

    # Shutdown
    await master_bot.stop()
    for assistant in assistant_manager.assistants:
        await assistant.stop()

if __name__ == "__main__":
    asyncio.run(main())
