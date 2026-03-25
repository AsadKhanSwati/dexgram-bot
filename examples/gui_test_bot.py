"""
GUI Test Bot — Tests every rich message type the Dark Link app can render.

Sends one of each message type so you can visually verify all bot GUI elements:
  1. Plain text with inline keyboard
  2. Product card with Buy/Cart buttons
  3. Catalog (horizontal carousel)
  4. Form (shipping info)
  5. Receipt
  6. Nested menu navigation

Run:
    1. Start SimpleX Chat CLI:  simplex-chat -p 5225 --create-bot-display-name "GUI Test"
    2. Run this bot:            python gui_test_bot.py
"""

from dexgram import Bot

bot = Bot(ws_url="ws://localhost:5225")


# ═══════════════════════════════════════════
#  1. Welcome — Plain text + Inline Keyboard
# ═══════════════════════════════════════════

@bot.on_contact_connected
async def welcome(contact):
    await bot.send_inline_keyboard(
        contact.id,
        "Welcome to GUI Test Bot!\n\nTap a button below to test each rich message type:",
        [
            [{"text": "Text + Buttons", "callback_data": "test:text"}],
            [{"text": "Product Card", "callback_data": "test:product"}],
            [{"text": "Catalog (Carousel)", "callback_data": "test:catalog"}],
            [{"text": "Form (Input)", "callback_data": "test:form"}],
            [{"text": "Receipt", "callback_data": "test:receipt"}],
            [{"text": "Nested Menu", "callback_data": "test:menu"}],
            [
                {"text": "URL Button", "url": "https://github.com/AsadKhanSwati/dexgram-bot"},
                {"text": "Pay Button", "pay": True},
            ],
        ],
    )


@bot.on_command("start")
async def start_cmd(contact, args):
    await welcome(contact)


@bot.on_command("help")
async def help_cmd(contact, args):
    await bot.send_text(
        contact.id,
        "Commands:\n"
        "/start — Show main menu\n"
        "/text — Text with buttons\n"
        "/product — Product card\n"
        "/catalog — Product carousel\n"
        "/form — Input form\n"
        "/receipt — Payment receipt\n"
        "/menu — Nested menu\n"
        "/all — Send ALL types at once"
    )


# ═══════════════════════════════════════════
#  2. Text + Inline Keyboard
# ═══════════════════════════════════════════

@bot.on_command("text")
async def text_cmd(contact, args):
    await send_text_test(contact)


@bot.on_callback("test:text")
async def cb_text(contact, callback):
    await send_text_test(contact)


async def send_text_test(contact):
    await bot.send_inline_keyboard(
        contact.id,
        "This is a TEXT message with inline keyboard.\n\n"
        "Each row can have 1-3 buttons.\n"
        "Buttons can trigger callbacks, open URLs, or start payments.",
        [
            [{"text": "Button A", "callback_data": "clicked:a"}],
            [
                {"text": "Left", "callback_data": "clicked:left"},
                {"text": "Center", "callback_data": "clicked:center"},
                {"text": "Right", "callback_data": "clicked:right"},
            ],
            [
                {"text": "Open GitHub", "url": "https://github.com/AsadKhanSwati/dexgram-bot"},
            ],
            [{"text": "← Back to Menu", "callback_data": "back:main"}],
        ],
    )


@bot.on_callback("clicked:*")
async def cb_clicked(contact, callback):
    button_name = callback.data.split(":")[1]
    await bot.send_inline_keyboard(
        contact.id,
        f"You clicked: {button_name.upper()}",
        [[{"text": "← Back to Menu", "callback_data": "back:main"}]],
    )


# ═══════════════════════════════════════════
#  3. Product Card
# ═══════════════════════════════════════════

@bot.on_command("product")
async def product_cmd(contact, args):
    await send_product_test(contact)


@bot.on_callback("test:product")
async def cb_product(contact, callback):
    await send_product_test(contact)


async def send_product_test(contact):
    await bot.send_product_card(
        contact.id,
        id="test-product-001",
        title="Dark Link Premium T-Shirt",
        price="0.005",
        currency="ETH",
        description="Limited edition black cotton tee with Dark Link logo. Sizes S-XXL. Ships worldwide.",
        network="ethereum",
        token_symbol="ETH",
        wallet_address="0x742d35Cc6634C0532925a3b844Bc9e7595f2bD18",
        keyboard=[
            [
                {"text": "Buy Now", "pay": True},
                {"text": "Add to Cart", "callback_data": "cart:test-product-001"},
            ],
            [{"text": "← Back to Menu", "callback_data": "back:main"}],
        ],
    )


@bot.on_callback("cart:*")
async def cb_cart(contact, callback):
    product_id = callback.data.split(":")[1]
    await bot.send_inline_keyboard(
        contact.id,
        f"Added {product_id} to cart!",
        [
            [{"text": "View Cart", "callback_data": "test:text"}],
            [{"text": "← Back to Menu", "callback_data": "back:main"}],
        ],
    )


# ═══════════════════════════════════════════
#  4. Catalog (Horizontal Carousel)
# ═══════════════════════════════════════════

@bot.on_command("catalog")
async def catalog_cmd(contact, args):
    await send_catalog_test(contact)


@bot.on_callback("test:catalog")
async def cb_catalog(contact, callback):
    await send_catalog_test(contact)


async def send_catalog_test(contact):
    await bot.send_catalog(
        contact.id,
        text="Featured Products",
        products=[
            {
                "id": "prod-1",
                "title": "Privacy Hoodie",
                "description": "Warm hoodie with 'Privacy is not a crime' print",
                "price": "0.012",
                "currency": "ETH",
                "network": "ethereum",
            },
            {
                "id": "prod-2",
                "title": "Crypto Sticker Pack",
                "description": "50 vinyl stickers with crypto themes",
                "price": "0.002",
                "currency": "ETH",
                "network": "ethereum",
            },
            {
                "id": "prod-3",
                "title": "Encrypted USB 64GB",
                "description": "Hardware-encrypted USB drive",
                "price": "0.025",
                "currency": "ETH",
                "network": "ethereum",
            },
            {
                "id": "prod-4",
                "title": "Node Runner Kit",
                "description": "Raspberry Pi 5 + case + SD card for running nodes",
                "price": "0.08",
                "currency": "ETH",
                "network": "ethereum",
            },
            {
                "id": "prod-5",
                "title": "Hardware Wallet",
                "description": "Cold storage for your crypto assets",
                "price": "0.045",
                "currency": "ETH",
                "network": "ethereum",
            },
        ],
    )
    await bot.send_inline_keyboard(
        contact.id,
        "Scroll left/right to browse. Tap 'View' on any product.",
        [[{"text": "← Back to Menu", "callback_data": "back:main"}]],
    )


@bot.on_callback("view:*")
async def cb_view_product(contact, callback):
    product_id = callback.data.split(":")[1]
    await bot.send_inline_keyboard(
        contact.id,
        f"You tapped View on product: {product_id}",
        [
            [{"text": "Buy This", "pay": True}],
            [{"text": "← Back to Catalog", "callback_data": "test:catalog"}],
        ],
    )


# ═══════════════════════════════════════════
#  5. Form (User Input)
# ═══════════════════════════════════════════

@bot.on_command("form")
async def form_cmd(contact, args):
    await send_form_test(contact)


@bot.on_callback("test:form")
async def cb_form(contact, callback):
    await send_form_test(contact)


async def send_form_test(contact):
    await bot.send_form(
        contact.id,
        id="shipping-form",
        title="Shipping Information",
        text="Please fill in your details to complete the order:",
        fields=[
            {"name": "full_name", "label": "Full Name", "field_type": "text", "placeholder": "John Doe"},
            {"name": "email", "label": "Email Address", "field_type": "email", "placeholder": "john@example.com"},
            {"name": "phone", "label": "Phone Number", "field_type": "phone", "placeholder": "+1 234 567 8900", "required": False},
            {"name": "address", "label": "Shipping Address", "field_type": "textarea", "placeholder": "123 Main St, City, Country"},
            {"name": "size", "label": "T-Shirt Size", "field_type": "dropdown", "options": ["S", "M", "L", "XL", "XXL"]},
        ],
        submit_label="Place Order",
        callback_data="form:shipping",
    )


@bot.on_callback("form:shipping")
async def cb_form_submit(contact, callback):
    form_data = callback.form_data or {}
    name = form_data.get("full_name", "Unknown")
    size = form_data.get("size", "N/A")
    await bot.send_inline_keyboard(
        contact.id,
        f"Order received!\n\nName: {name}\nSize: {size}\n\nThank you for your purchase!",
        [
            [{"text": "Track Order", "callback_data": "clicked:track"}],
            [{"text": "← Back to Menu", "callback_data": "back:main"}],
        ],
    )


# ═══════════════════════════════════════════
#  6. Receipt
# ═══════════════════════════════════════════

@bot.on_command("receipt")
async def receipt_cmd(contact, args):
    await send_receipt_test(contact)


@bot.on_callback("test:receipt")
async def cb_receipt(contact, callback):
    await send_receipt_test(contact)


async def send_receipt_test(contact):
    await bot.send_receipt(
        contact.id,
        text="Payment Confirmed!\n\nOrder: Dark Link T-Shirt (XL)\nAmount: 0.005 ETH\nTx: 0x7a8f...3b2d\nStatus: Confirmed (12 blocks)",
        keyboard=[
            [{"text": "View on Explorer", "url": "https://etherscan.io"}],
            [{"text": "← Back to Menu", "callback_data": "back:main"}],
        ],
    )


# ═══════════════════════════════════════════
#  7. Nested Menu
# ═══════════════════════════════════════════

@bot.on_command("menu")
async def menu_cmd(contact, args):
    await send_menu_test(contact)


@bot.on_callback("test:menu")
async def cb_menu(contact, callback):
    await send_menu_test(contact)


async def send_menu_test(contact):
    await bot.send_inline_keyboard(
        contact.id,
        "Nested Menu Test\n\nChoose a category:",
        [
            [{"text": "Electronics", "callback_data": "menu:electronics"}],
            [{"text": "Clothing", "callback_data": "menu:clothing"}],
            [{"text": "Accessories", "callback_data": "menu:accessories"}],
            [{"text": "← Back to Menu", "callback_data": "back:main"}],
        ],
    )


@bot.on_callback("menu:electronics")
async def cb_electronics(contact, callback):
    await bot.send_inline_keyboard(
        contact.id,
        "Electronics:",
        [
            [{"text": "USB Keys", "callback_data": "clicked:usb"}],
            [{"text": "Hardware Wallets", "callback_data": "clicked:wallet"}],
            [{"text": "Node Kits", "callback_data": "clicked:node"}],
            [{"text": "← Back", "callback_data": "test:menu"}],
        ],
    )


@bot.on_callback("menu:clothing")
async def cb_clothing(contact, callback):
    await bot.send_inline_keyboard(
        contact.id,
        "Clothing:",
        [
            [{"text": "T-Shirts", "callback_data": "clicked:tshirt"}],
            [{"text": "Hoodies", "callback_data": "clicked:hoodie"}],
            [{"text": "Caps", "callback_data": "clicked:cap"}],
            [{"text": "← Back", "callback_data": "test:menu"}],
        ],
    )


@bot.on_callback("menu:accessories")
async def cb_accessories(contact, callback):
    await bot.send_inline_keyboard(
        contact.id,
        "Accessories:",
        [
            [{"text": "Sticker Packs", "callback_data": "clicked:stickers"}],
            [{"text": "Keychains", "callback_data": "clicked:keychain"}],
            [{"text": "← Back", "callback_data": "test:menu"}],
        ],
    )


# ═══════════════════════════════════════════
#  8. Send ALL types at once
# ═══════════════════════════════════════════

@bot.on_command("all")
async def all_cmd(contact, args):
    await bot.send_text(contact.id, "Sending all GUI element types...")
    await send_text_test(contact)
    await send_product_test(contact)
    await send_catalog_test(contact)
    await send_form_test(contact)
    await send_receipt_test(contact)
    await send_menu_test(contact)
    await bot.send_text(contact.id, "All 6 types sent! Scroll up to see each one.")


# ═══════════════════════════════════════════
#  Back to main menu handler
# ═══════════════════════════════════════════

@bot.on_callback("back:main")
async def cb_back(contact, callback):
    await welcome(contact)


# ═══════════════════════════════════════════
#  Fallback
# ═══════════════════════════════════════════

@bot.on_message
async def fallback(contact, text):
    await bot.send_inline_keyboard(
        contact.id,
        f"You said: \"{text}\"\n\nI'm a test bot. Use the buttons or type /help for commands.",
        [
            [{"text": "Main Menu", "callback_data": "back:main"}],
            [{"text": "Help", "callback_data": "clicked:help"}],
        ],
    )


@bot.on_callback("clicked:help")
async def cb_help(contact, callback):
    await help_cmd(contact, "")


# ═══════════════════════════════════════════

if __name__ == "__main__":
    print("GUI Test Bot starting...")
    print("Every GUI element type will be testable.")
    print("Connect to the bot and it will show the main menu.")
    bot.run()
