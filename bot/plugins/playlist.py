from pyrogram import Client, filters
from pyrogram.types import Message
from db.core import JSONDatabase

@Client.on_message(filters.command("playlist") & filters.private)
async def playlist_handler(client: Client, message: Message):
    if len(message.command) < 2:
        return await message.reply("Usage: /playlist <save|load|list> [name]")

    cmd = message.command[1]
    user_id = message.from_user.id
    db = JSONDatabase("db/users.json")
    user_data = await db.get(str(user_id), {})
    playlists = user_data.get("playlists", {})

    if cmd == "save":
        if len(message.command) < 3:
            return await message.reply("Provide a name for the playlist.")
        name = message.command[2]
        # In a real app, we'd save the current queue
        # For now, just a placeholder
        playlists[name] = [{"title": "Sample Song", "url": "https://..."}]
        user_data["playlists"] = playlists
        await db.set(str(user_id), user_data)
        await message.reply(f"Playlist '{name}' saved.")

    elif cmd == "list":
        if not playlists:
            return await message.reply("No playlists found.")
        text = "Your Playlists:\n" + "\n".join(playlists.keys())
        await message.reply(text)

    elif cmd == "load":
        if len(message.command) < 3:
            return await message.reply("Provide the playlist name to load.")
        name = message.command[2]
        if name in playlists:
            # Logic to add to queue...
            await message.reply(f"Loaded playlist '{name}' into queue.")
        else:
            await message.reply("Playlist not found.")
