"""
FAQ Bot — Command-driven FAQ/help bot with nested menus.

Demonstrates:
  - Inline keyboards for menu navigation
  - Command handlers for direct access
  - Nested callback routing with wildcards

Run:
    1. Start SimpleX Chat CLI:  simplex-chat -p 5225 --create-bot-display-name "FAQ Bot"
    2. Run this bot:            python faq_bot.py
"""

from dexgram import Bot

bot = Bot(ws_url="ws://localhost:5225")

FAQ = {
    "general": {
        "title": "General Questions",
        "items": {
            "what": {
                "q": "What is Dark Link?",
                "a": "Dark Link is a privacy-focused messaging app with built-in crypto wallet, "
                     "based on the SimpleX protocol. No phone number or email required.",
            },
            "privacy": {
                "q": "How is my privacy protected?",
                "a": "Dark Link uses end-to-end encryption, doesn't require any personal identifiers, "
                     "and uses double-ratchet protocol for forward secrecy. Your messages can't be "
                     "read by anyone except the intended recipient.",
            },
            "platforms": {
                "q": "Which platforms are supported?",
                "a": "Dark Link is available on Android and Desktop (Windows, macOS, Linux).",
            },
        },
    },
    "wallet": {
        "title": "Wallet & Payments",
        "items": {
            "networks": {
                "q": "Which blockchain networks are supported?",
                "a": "Dark Link wallet supports 15 networks: Bitcoin, Ethereum, BSC, Solana, "
                     "Polygon, Arbitrum, Optimism, Avalanche, Base, Tron, Litecoin, Dogecoin, "
                     "XRP, Cardano, and NEAR.",
            },
            "send": {
                "q": "How do I send crypto in a chat?",
                "a": "Open a chat, tap the attachment icon, select 'Payment', choose the network "
                     "and amount, then send. The recipient gets a payment invoice they can accept.",
            },
            "fees": {
                "q": "What are the transaction fees?",
                "a": "Dark Link doesn't charge any extra fees. You only pay the standard blockchain "
                     "network fees (gas fees) for your transaction.",
            },
        },
    },
    "bots": {
        "title": "Bots & Developers",
        "items": {
            "create": {
                "q": "How do I create a bot?",
                "a": "Install the dexgram-bot Python SDK:\n\n"
                     "  pip install dexgram-bot\n\n"
                     "Then create a bot script using the @bot.on_command and @bot.on_callback "
                     "decorators. See the examples in the SDK repository.",
            },
            "sdk": {
                "q": "Which programming languages are supported for bots?",
                "a": "Currently Python (dexgram-bot) and TypeScript (simplex-chat-client) are "
                     "available. Any language that supports WebSockets can connect to the CLI.",
            },
            "rich": {
                "q": "Can bots send rich messages?",
                "a": "Yes! With the dexgram-bot SDK, bots can send inline keyboards, product cards, "
                     "catalogs, forms, and payment requests. The Dark Link app renders them as "
                     "interactive UI components.",
            },
        },
    },
}


@bot.on_contact_connected
async def welcome(contact):
    await show_main_menu(contact)


@bot.on_command("start")
async def start_cmd(contact, args):
    await show_main_menu(contact)


@bot.on_command("help")
async def help_cmd(contact, args):
    await show_main_menu(contact)


async def show_main_menu(contact):
    await bot.send_inline_keyboard(
        contact.id,
        "Welcome to the FAQ Bot! Choose a topic:",
        [
            [{"text": cat["title"], "callback_data": f"cat:{key}"}]
            for key, cat in FAQ.items()
        ],
    )


@bot.on_callback("cat:*")
async def show_category(contact, callback):
    cat_key = callback.data.split(":")[1]
    category = FAQ.get(cat_key)
    if not category:
        await bot.send_text(contact.id, "Category not found.")
        return

    await bot.send_inline_keyboard(
        contact.id,
        f"{category['title']}:",
        [
            [{"text": item["q"], "callback_data": f"faq:{cat_key}:{key}"}]
            for key, item in category["items"].items()
        ]
        + [[{"text": "← Back to Topics", "callback_data": "menu:main"}]],
    )


@bot.on_callback("faq:*")
async def show_answer(contact, callback):
    parts = callback.data.split(":")
    if len(parts) < 3:
        return
    cat_key, item_key = parts[1], parts[2]
    category = FAQ.get(cat_key)
    if not category:
        return
    item = category["items"].get(item_key)
    if not item:
        return

    await bot.send_inline_keyboard(
        contact.id,
        f"Q: {item['q']}\n\n{item['a']}",
        [
            [{"text": f"← Back to {category['title']}", "callback_data": f"cat:{cat_key}"}],
            [{"text": "← Main Menu", "callback_data": "menu:main"}],
        ],
    )


@bot.on_callback("menu:main")
async def cb_main(contact, callback):
    await show_main_menu(contact)


@bot.on_message
async def search(contact, text):
    text_lower = text.lower()
    results = []
    for cat_key, category in FAQ.items():
        for item_key, item in category["items"].items():
            if text_lower in item["q"].lower() or text_lower in item["a"].lower():
                results.append((cat_key, item_key, item))

    if results:
        await bot.send_inline_keyboard(
            contact.id,
            f"Found {len(results)} result(s) for '{text}':",
            [
                [{"text": item["q"], "callback_data": f"faq:{cat_key}:{item_key}"}]
                for cat_key, item_key, item in results[:5]
            ]
            + [[{"text": "← Main Menu", "callback_data": "menu:main"}]],
        )
    else:
        await bot.send_inline_keyboard(
            contact.id,
            f"No results for '{text}'. Browse by topic:",
            [
                [{"text": cat["title"], "callback_data": f"cat:{key}"}]
                for key, cat in FAQ.items()
            ],
        )


if __name__ == "__main__":
    bot.run()
