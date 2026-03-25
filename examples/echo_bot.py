"""
Echo Bot — Minimal example that echoes back every message.

Run:
    1. Start SimpleX Chat CLI:  simplex-chat -p 5225
    2. Run this bot:            python echo_bot.py
"""

from dexgram import Bot

bot = Bot(
    ws_url="ws://localhost:5225",
    welcome_message="Hello! I'm an echo bot. Send me anything and I'll repeat it back.",
)


@bot.on_command("start")
async def start(contact, args):
    await bot.send_text(contact.id, "I'm already running! Just send me a message.")


@bot.on_command("help")
async def help_cmd(contact, args):
    await bot.send_inline_keyboard(
        contact.id,
        "I echo back everything you send. Try these:",
        [
            [{"text": "Say Hello", "callback_data": "say:hello"}],
            [{"text": "Say Goodbye", "callback_data": "say:goodbye"}],
        ],
    )


@bot.on_callback("say:*")
async def say_callback(contact, callback):
    word = callback.data.split(":")[1]
    await bot.send_text(contact.id, f"{word.capitalize()}! 👋")


@bot.on_message
async def echo(contact, text):
    await bot.send_text(contact.id, f"You said: {text}")


if __name__ == "__main__":
    bot.run()
