from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from bot.clone_manager import clone_manager
from db.core import JSONDatabase

@Client.on_message(filters.command("clone") & filters.private)
async def clone_command(client: Client, message: Message):
    if len(message.command) < 2:
        return await message.reply("Usage: /clone <bot_token>")

    bot_token = message.command[1]
    m = await message.reply("Cloning bot...")

    try:
        new_client, created = await clone_manager.start_clone(bot_token)
        if created:
            me = await new_client.get_me()
            await m.edit(f"Successfully cloned: @{me.username}")
        else:
            await m.edit("This bot is already cloned and running.")
    except Exception as e:
        await m.edit(f"Failed to clone bot: {e}")

@Client.on_message(filters.command("settings") & filters.private)
async def settings_handler(client: Client, message: Message):
    # This would be the per-clone admin panel
    # We identify the clone by the current client (if it's a clone)
    me = await client.get_me()
    db = JSONDatabase.get_clone_db(me.id)

    settings = await db.all()

    text = f"Settings for **{me.first_name}**\n\n"
    text += f"Welcome Text: {settings.get('welcome_text', 'Default')}\n"
    text += f"VPlay Enabled: {settings.get('vplay_enabled', True)}\n"

    buttons = [
        [InlineKeyboardButton("Toggle VPlay", callback_data="toggle_vplay")],
        [InlineKeyboardButton("Change Welcome Text", callback_data="edit_welcome")],
    ]

    await message.reply(text, reply_markup=InlineKeyboardMarkup(buttons))
