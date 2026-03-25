"""
Shop Bot — E-commerce bot with product catalog, cart, and crypto payments.

Demonstrates:
  - Inline keyboards for navigation
  - Product cards with Buy buttons
  - Catalog (horizontal carousel)
  - Forms for shipping info
  - Payment integration with the wallet

Run:
    1. Start SimpleX Chat CLI:  simplex-chat -p 5225 --create-bot-display-name "CryptoShop"
    2. Run this bot:            python shop_bot.py
"""

from dexgram import Bot, InlineButton

bot = Bot(ws_url="ws://localhost:5225")

PRODUCTS = {
    "tshirt-black": {
        "id": "tshirt-black",
        "title": "Dark Link T-Shirt (Black)",
        "description": "Premium cotton t-shirt with Dark Link logo. Sizes S-XXL.",
        "price": "0.005",
        "currency": "ETH",
        "network": "ethereum",
        "image_url": "https://example.com/tshirt-black.jpg",
    },
    "hoodie-gray": {
        "id": "hoodie-gray",
        "title": "Privacy Hoodie (Gray)",
        "description": "Warm hoodie with 'Privacy is not a crime' print.",
        "price": "0.012",
        "currency": "ETH",
        "network": "ethereum",
        "image_url": "https://example.com/hoodie-gray.jpg",
    },
    "sticker-pack": {
        "id": "sticker-pack",
        "title": "Crypto Sticker Pack",
        "description": "50 vinyl stickers with crypto & privacy themes.",
        "price": "0.002",
        "currency": "ETH",
        "network": "ethereum",
        "image_url": "https://example.com/stickers.jpg",
    },
    "usb-key": {
        "id": "usb-key",
        "title": "Encrypted USB Key (64GB)",
        "description": "Hardware-encrypted USB drive with secure partition.",
        "price": "0.025",
        "currency": "ETH",
        "network": "ethereum",
        "image_url": "https://example.com/usb-key.jpg",
    },
}

WALLET_ADDRESS = "0x742d35Cc6634C0532925a3b844Bc9e7595f2bD18"

user_carts: dict[int, list[str]] = {}


@bot.on_contact_connected
async def welcome(contact):
    await bot.send_inline_keyboard(
        contact.id,
        "Welcome to CryptoShop! Browse our products and pay with crypto.",
        [
            [{"text": "Browse Catalog", "callback_data": "menu:catalog"}],
            [
                {"text": "My Cart", "callback_data": "menu:cart"},
                {"text": "Help", "callback_data": "menu:help"},
            ],
        ],
    )


@bot.on_command("start")
async def start_cmd(contact, args):
    await welcome(contact)


@bot.on_command("catalog")
async def catalog_cmd(contact, args):
    await show_catalog(contact)


@bot.on_command("cart")
async def cart_cmd(contact, args):
    await show_cart(contact)


@bot.on_command("help")
async def help_cmd(contact, args):
    await bot.send_inline_keyboard(
        contact.id,
        "CryptoShop Commands:\n"
        "/catalog — Browse all products\n"
        "/cart — View your cart\n"
        "/checkout — Proceed to payment\n"
        "/help — Show this help",
        [
            [{"text": "Browse Catalog", "callback_data": "menu:catalog"}],
        ],
    )


async def show_catalog(contact):
    await bot.send_catalog(
        contact.id,
        products=list(PRODUCTS.values()),
        text="Our Products",
    )
    await bot.send_inline_keyboard(
        contact.id,
        "Tap a product to see details, or add to cart:",
        [
            [{"text": p["title"].split("(")[0].strip(), "callback_data": f"view:{pid}"}]
            for pid, p in PRODUCTS.items()
        ],
    )


async def show_cart(contact):
    cart = user_carts.get(contact.id, [])
    if not cart:
        await bot.send_inline_keyboard(
            contact.id,
            "Your cart is empty.",
            [[{"text": "Browse Catalog", "callback_data": "menu:catalog"}]],
        )
        return

    total = sum(float(PRODUCTS[pid]["price"]) for pid in cart if pid in PRODUCTS)
    items_text = "\n".join(
        f"  - {PRODUCTS[pid]['title']} ({PRODUCTS[pid]['price']} ETH)"
        for pid in cart if pid in PRODUCTS
    )
    await bot.send_inline_keyboard(
        contact.id,
        f"Your Cart ({len(cart)} items):\n{items_text}\n\nTotal: {total:.4f} ETH",
        [
            [{"text": "Checkout", "callback_data": "menu:checkout"}],
            [{"text": "Clear Cart", "callback_data": "cart:clear"}],
            [{"text": "Continue Shopping", "callback_data": "menu:catalog"}],
        ],
    )


@bot.on_callback("menu:catalog")
async def cb_catalog(contact, callback):
    await show_catalog(contact)


@bot.on_callback("menu:cart")
async def cb_cart(contact, callback):
    await show_cart(contact)


@bot.on_callback("menu:help")
async def cb_help(contact, callback):
    await help_cmd(contact, "")


@bot.on_callback("menu:checkout")
async def cb_checkout(contact, callback):
    cart = user_carts.get(contact.id, [])
    if not cart:
        await bot.send_text(contact.id, "Your cart is empty!")
        return

    await bot.send_form(
        contact.id,
        id="shipping",
        title="Shipping Information",
        fields=[
            {"name": "name", "label": "Full Name", "field_type": "text"},
            {"name": "email", "label": "Email", "field_type": "email"},
            {"name": "address", "label": "Shipping Address", "field_type": "textarea"},
            {"name": "country", "label": "Country", "field_type": "dropdown",
             "options": ["United States", "Canada", "United Kingdom", "Germany", "Other"]},
        ],
        submit_label="Proceed to Payment",
        callback_data="checkout:shipping",
        text="Please fill in your shipping details:",
    )


@bot.on_callback("checkout:shipping")
async def cb_shipping_done(contact, callback):
    cart = user_carts.get(contact.id, [])
    total = sum(float(PRODUCTS[pid]["price"]) for pid in cart if pid in PRODUCTS)

    await bot.send_payment_request(
        contact_id=contact.id,
        amount=f"{total:.4f}",
        currency="ETH",
        network="ethereum",
        wallet_address=WALLET_ADDRESS,
        memo=f"CryptoShop order ({len(cart)} items)",
    )

    user_carts[contact.id] = []


@bot.on_callback("view:*")
async def cb_view_product(contact, callback):
    product_id = callback.data.split(":")[1]
    product = PRODUCTS.get(product_id)
    if not product:
        await bot.send_text(contact.id, "Product not found.")
        return

    await bot.send_product_card(
        contact.id,
        id=product["id"],
        title=product["title"],
        price=product["price"],
        currency=product["currency"],
        description=product["description"],
        image_url=product.get("image_url"),
        network=product.get("network"),
        wallet_address=WALLET_ADDRESS,
        keyboard=[
            [
                {"text": "Add to Cart", "callback_data": f"cart:add:{product_id}"},
                {"text": "Buy Now", "pay": True},
            ],
            [{"text": "Back to Catalog", "callback_data": "menu:catalog"}],
        ],
    )


@bot.on_callback("cart:add:*")
async def cb_add_to_cart(contact, callback):
    product_id = callback.data.split(":")[2]
    if product_id not in PRODUCTS:
        await bot.send_text(contact.id, "Product not found.")
        return

    if contact.id not in user_carts:
        user_carts[contact.id] = []
    user_carts[contact.id].append(product_id)

    product = PRODUCTS[product_id]
    await bot.send_inline_keyboard(
        contact.id,
        f"Added {product['title']} to cart!",
        [
            [{"text": "View Cart", "callback_data": "menu:cart"}],
            [{"text": "Continue Shopping", "callback_data": "menu:catalog"}],
        ],
    )


@bot.on_callback("cart:clear")
async def cb_clear_cart(contact, callback):
    user_carts[contact.id] = []
    await bot.send_inline_keyboard(
        contact.id,
        "Cart cleared.",
        [[{"text": "Browse Catalog", "callback_data": "menu:catalog"}]],
    )


@bot.on_message
async def fallback(contact, text):
    await bot.send_inline_keyboard(
        contact.id,
        f"I didn't understand '{text}'. Try one of these:",
        [
            [{"text": "Browse Catalog", "callback_data": "menu:catalog"}],
            [{"text": "My Cart", "callback_data": "menu:cart"}],
            [{"text": "Help", "callback_data": "menu:help"}],
        ],
    )


if __name__ == "__main__":
    bot.run()
