"""
DarkStore Bot — Full-featured shopping store with shoes, watches, shirts, sports items.

Features:
  - 4 categories with product images
  - Shopping cart (add / remove / view)
  - Bill summary with itemized receipt
  - Order tracking with status updates
  - Crypto payment (ETH / USDT / BTC wallet selection)
  - Bank transfer with account details
  - Shipping address form

Run:
    1. Start SimpleX Chat CLI:  simplex-chat -p 5225
    2. Run this bot:            python darkstore_bot.py
"""

from __future__ import annotations

import os
import uuid
import time
from dataclasses import dataclass, field
from dexgram import Bot, InlineButton, image_to_data_uri

bot = Bot(ws_url="ws://localhost:5225")

BOT_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BOT_DIR, "images")


SUPPORTED_EXTENSIONS = (".jpg", ".jpeg", ".png")


def img(name: str) -> str:
    """Return absolute path to a product image. Accepts name with or without extension.
    Searches for .jpg, .jpeg, and .png automatically."""
    base = os.path.join(IMAGES_DIR, name)
    if os.path.splitext(name)[1].lower() in SUPPORTED_EXTENSIONS:
        return base
    for ext in SUPPORTED_EXTENSIONS:
        path = base + ext
        if os.path.isfile(path):
            return path
    return base + ".jpg"

# ─── Crypto Wallets ────────────────────────────────────────────────────────────

WALLETS = {
    "ETH":  "0x742d35Cc6634C0532925a3b844Bc9e7595f2bD18",
    "USDT": "0x742d35Cc6634C0532925a3b844Bc9e7595f2bD18",
    "BTC":  "bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh",
}

BANK_DETAILS = (
    "🏦  Bank Transfer Details\n"
    "━━━━━━━━━━━━━━━━━━━━━━\n"
    "Bank Name: DarkLink National Bank\n"
    "Account Title: DarkStore LLC\n"
    "Account #: 0012-3456-7890\n"
    "IBAN: PK36MEZN0012345678901234\n"
    "SWIFT: MEZNPKKA\n"
    "Branch Code: 0156\n"
    "━━━━━━━━━━━━━━━━━━━━━━\n"
    "Send screenshot after payment."
)

# ─── Product Catalog ───────────────────────────────────────────────────────────

PRODUCTS = {
    # ── Shoes (test images: reusing watch images) ──
    "shoe-airmax": {
        "id": "shoe-airmax",
        "title": "Nike Air Max 90",
        "description": "Classic Air Max 90 — breathable mesh upper, visible Air cushioning. Sizes 7-13.",
        "price": "120.00",
        "currency": "USD",
        "category": "shoes",
        "image_file": img("ap"),
    },
    "shoe-jordan": {
        "id": "shoe-jordan",
        "title": "Air Jordan 1 Retro High",
        "description": "Iconic high-top basketball sneaker. Premium leather, Nike Air sole. Sizes 7-13.",
        "price": "180.00",
        "currency": "USD",
        "category": "shoes",
        "image_file": img("omega"),
    },
    "shoe-yeezy": {
        "id": "shoe-yeezy",
        "title": "Adidas Yeezy Boost 350",
        "description": "Primeknit upper, Boost midsole for ultimate comfort. Sizes 6-12.",
        "price": "230.00",
        "currency": "USD",
        "category": "shoes",
        "image_file": img("patek"),
    },

    # ── Watches ──
    "watch-casio": {
        "id": "watch-casio",
        "title": "Casio G-Shock GA-2100",
        "description": "Carbon Core Guard, 200m water resistance, LED light. Matte black.",
        "price": "99.00",
        "currency": "USD",
        "category": "watches",
        "image_file": img("rm"),
    },
    "watch-apple": {
        "id": "watch-apple",
        "title": "Apple Watch Ultra 2",
        "description": "49mm titanium case, precision dual-frequency GPS, 100m water resistance.",
        "price": "799.00",
        "currency": "USD",
        "category": "watches",
        "image_file": img("ap"),
    },
    "watch-rolex": {
        "id": "watch-rolex",
        "title": "Rolex Submariner Date",
        "description": "Oystersteel, Cerachrom bezel, 300m waterproof. 41mm automatic.",
        "price": "9150.00",
        "currency": "USD",
        "category": "watches",
        "image_file": img("rolex"),
    },

    # ── Shirts (test images: reusing watch images) ──
    "shirt-polo": {
        "id": "shirt-polo",
        "title": "Ralph Lauren Polo Classic",
        "description": "Iconic mesh polo shirt. 100% cotton, signature pony logo. S-XXL.",
        "price": "89.00",
        "currency": "USD",
        "category": "shirts",
        "image_file": img("omega"),
    },
    "shirt-supreme": {
        "id": "shirt-supreme",
        "title": "Supreme Box Logo Tee",
        "description": "Classic Supreme box logo on premium cotton tee. Limited edition. S-XL.",
        "price": "148.00",
        "currency": "USD",
        "category": "shirts",
        "image_file": img("patek"),
    },
    "shirt-darklink": {
        "id": "shirt-darklink",
        "title": "DarkLink Privacy Hoodie",
        "description": "Premium fleece hoodie with 'Privacy Is A Right' embroidery. S-XXL.",
        "price": "65.00",
        "currency": "USD",
        "category": "shirts",
        "image_file": img("rm"),
    },

    # ── Sports (test images: reusing watch images) ──
    "sport-ball": {
        "id": "sport-ball",
        "title": "Nike Flight Football",
        "description": "FIFA Quality Pro match ball. Aerowsculpt technology, size 5.",
        "price": "55.00",
        "currency": "USD",
        "category": "sports",
        "image_file": img("rolex"),
    },
    "sport-gloves": {
        "id": "sport-gloves",
        "title": "Everlast Boxing Gloves 12oz",
        "description": "Premium synthetic leather, EverDri lining, thumb-lock. 12 oz.",
        "price": "45.00",
        "currency": "USD",
        "category": "sports",
        "image_file": img("ap"),
    },
    "sport-racket": {
        "id": "sport-racket",
        "title": "Wilson Pro Staff Tennis Racket",
        "description": "Braided Graphite frame, 97 sq in head. Federer's weapon of choice.",
        "price": "249.00",
        "currency": "USD",
        "category": "sports",
        "image_file": img("omega"),
    },
}

for _pid, _prod in PRODUCTS.items():
    _img_path = _prod.get("image_file", "")
    if _img_path and os.path.isfile(_img_path):
        _prod["image_url"] = image_to_data_uri(_img_path, max_dimension=250, quality=50)
        _prod["thumb_url"] = image_to_data_uri(_img_path, max_dimension=60, quality=30)

CATEGORIES = {
    "shoes":   {"emoji": "👟", "label": "Shoes"},
    "watches": {"emoji": "⌚", "label": "Watches"},
    "shirts":  {"emoji": "👕", "label": "Shirts"},
    "sports":  {"emoji": "🏀", "label": "Sports"},
}

# ─── Order Tracking ────────────────────────────────────────────────────────────

ORDER_STATUSES = ["Confirmed", "Processing", "Shipped", "Out for Delivery", "Delivered"]

@dataclass
class Order:
    order_id: str
    contact_id: int
    items: list[str]
    total: float
    payment_method: str
    status: int = 0  # index into ORDER_STATUSES
    timestamp: float = field(default_factory=time.time)

    @property
    def status_text(self) -> str:
        return ORDER_STATUSES[self.status]

    def progress_bar(self) -> str:
        filled = self.status + 1
        bar = "●" * filled + "○" * (len(ORDER_STATUSES) - filled)
        labels = "  ".join(
            f"{'✓' if i <= self.status else '•'} {s}"
            for i, s in enumerate(ORDER_STATUSES)
        )
        return f"[{bar}]\n{labels}"

# Per-user state
user_carts: dict[int, list[str]] = {}
user_orders: dict[int, list[Order]] = {}
pending_payment: dict[int, dict] = {}


# ═══════════════════════════════════════════════════════════════════════════════
#  WELCOME & MAIN MENU
# ═══════════════════════════════════════════════════════════════════════════════

@bot.on_contact_connected
async def welcome(contact):
    await send_main_menu(contact.id)


@bot.on_command("start")
async def cmd_start(contact, args):
    await send_main_menu(contact.id)


@bot.on_command("menu")
async def cmd_menu(contact, args):
    await send_main_menu(contact.id)


async def send_main_menu(cid: int):
    await bot.send_inline_keyboard(
        cid,
        "🛍  Welcome to DarkStore!\n\n"
        "Your one-stop shop for premium shoes, watches, shirts & sports gear.\n"
        "Pay with crypto or bank transfer.",
        [
            [
                {"text": "👟 Shoes", "callback_data": "cat:shoes"},
                {"text": "⌚ Watches", "callback_data": "cat:watches"},
            ],
            [
                {"text": "👕 Shirts", "callback_data": "cat:shirts"},
                {"text": "🏀 Sports", "callback_data": "cat:sports"},
            ],
            [
                {"text": "🛒 My Cart", "callback_data": "menu:cart"},
                {"text": "📦 Track Order", "callback_data": "menu:orders"},
            ],
            [{"text": "❓ Help", "callback_data": "menu:help"}],
        ],
    )


# ═══════════════════════════════════════════════════════════════════════════════
#  CATEGORY BROWSING
# ═══════════════════════════════════════════════════════════════════════════════

@bot.on_callback("cat:*")
async def cb_category(contact, callback):
    cat_key = callback.data.split(":")[1]
    cat = CATEGORIES.get(cat_key)
    if not cat:
        await bot.send_text(contact.id, "Category not found.")
        return

    items = [p for p in PRODUCTS.values() if p["category"] == cat_key]

    catalog_items = [
        {**p, "image_url": p.get("thumb_url", "")} for p in items
    ]

    await bot.send_catalog(
        contact.id,
        products=catalog_items,
        text=f"{cat['emoji']}  {cat['label']} Collection",
    )

    buttons = [
        [{"text": p["title"], "callback_data": f"view:{p['id']}"}]
        for p in items
    ]
    buttons.append([{"text": "⬅ Back to Menu", "callback_data": "menu:main"}])

    await bot.send_inline_keyboard(
        contact.id,
        "Tap a product for details or add to cart:",
        buttons,
    )


# ═══════════════════════════════════════════════════════════════════════════════
#  PRODUCT DETAIL
# ═══════════════════════════════════════════════════════════════════════════════

@bot.on_callback("view:*")
async def cb_view_product(contact, callback):
    pid = callback.data.split(":")[1]
    product = PRODUCTS.get(pid)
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
        keyboard=[
            [
                {"text": "🛒 Add to Cart", "callback_data": f"cart:add:{pid}"},
                {"text": "⚡ Buy Now", "callback_data": f"buynow:{pid}"},
            ],
            [
                {"text": f"⬅ {CATEGORIES[product['category']]['label']}", "callback_data": f"cat:{product['category']}"},
                {"text": "🏠 Menu", "callback_data": "menu:main"},
            ],
        ],
    )


# ═══════════════════════════════════════════════════════════════════════════════
#  SHOPPING CART
# ═══════════════════════════════════════════════════════════════════════════════

@bot.on_callback("cart:add:*")
async def cb_add_cart(contact, callback):
    pid = callback.data.split(":")[2]
    if pid not in PRODUCTS:
        await bot.send_text(contact.id, "Product not found.")
        return

    user_carts.setdefault(contact.id, []).append(pid)
    p = PRODUCTS[pid]
    count = len(user_carts[contact.id])

    await bot.send_inline_keyboard(
        contact.id,
        f"✅  Added  {p['title']}  to cart!\n\nYou have {count} item(s) in your cart.",
        [
            [{"text": "🛒 View Cart", "callback_data": "menu:cart"}],
            [{"text": "🛍 Continue Shopping", "callback_data": "menu:main"}],
        ],
    )


@bot.on_callback("cart:remove:*")
async def cb_remove_cart(contact, callback):
    pid = callback.data.split(":")[2]
    cart = user_carts.get(contact.id, [])
    if pid in cart:
        cart.remove(pid)
        await bot.send_text(contact.id, f"Removed {PRODUCTS[pid]['title']} from cart.")
    await show_cart(contact.id)


@bot.on_callback("cart:clear")
async def cb_clear_cart(contact, callback):
    user_carts[contact.id] = []
    await bot.send_inline_keyboard(
        contact.id,
        "🗑  Cart cleared.",
        [[{"text": "🛍 Continue Shopping", "callback_data": "menu:main"}]],
    )


@bot.on_callback("menu:cart")
@bot.on_command("cart")
async def cb_cart(contact, *_):
    await show_cart(contact.id)


async def show_cart(cid: int):
    cart = user_carts.get(cid, [])
    if not cart:
        await bot.send_inline_keyboard(
            cid,
            "🛒  Your cart is empty.",
            [[{"text": "🛍 Browse Store", "callback_data": "menu:main"}]],
        )
        return

    lines = []
    total = 0.0
    for i, pid in enumerate(cart, 1):
        p = PRODUCTS.get(pid)
        if not p:
            continue
        price = float(p["price"])
        total += price
        lines.append(f"{i}. {p['title']}  —  ${p['price']}")

    items_text = "\n".join(lines)

    remove_buttons = [
        [{"text": f"❌ Remove {PRODUCTS[pid]['title'][:20]}", "callback_data": f"cart:remove:{pid}"}]
        for pid in dict.fromkeys(cart)
        if pid in PRODUCTS
    ]

    await bot.send_inline_keyboard(
        cid,
        f"🛒  Your Cart  ({len(cart)} items)\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"{items_text}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 Total:  ${total:.2f}",
        remove_buttons + [
            [{"text": "💳 Checkout", "callback_data": "checkout:start"}],
            [
                {"text": "🗑 Clear Cart", "callback_data": "cart:clear"},
                {"text": "🛍 Continue Shopping", "callback_data": "menu:main"},
            ],
        ],
    )


# ═══════════════════════════════════════════════════════════════════════════════
#  BUY NOW (single item quick purchase)
# ═══════════════════════════════════════════════════════════════════════════════

@bot.on_callback("buynow:*")
async def cb_buy_now(contact, callback):
    pid = callback.data.split(":")[1]
    if pid not in PRODUCTS:
        await bot.send_text(contact.id, "Product not found.")
        return

    user_carts[contact.id] = [pid]
    await start_checkout(contact.id)


# ═══════════════════════════════════════════════════════════════════════════════
#  CHECKOUT FLOW
# ═══════════════════════════════════════════════════════════════════════════════

@bot.on_callback("checkout:start")
async def cb_checkout_start(contact, callback):
    await start_checkout(contact.id)


async def start_checkout(cid: int):
    cart = user_carts.get(cid, [])
    if not cart:
        await bot.send_text(cid, "Your cart is empty!")
        return

    total = sum(float(PRODUCTS[pid]["price"]) for pid in cart if pid in PRODUCTS)

    await bot.send_form(
        cid,
        id="shipping",
        title="📦 Shipping Information",
        fields=[
            {"name": "name", "label": "Full Name", "field_type": "text", "placeholder": "John Doe"},
            {"name": "phone", "label": "Phone Number", "field_type": "phone", "placeholder": "+1 234 567 8900"},
            {"name": "email", "label": "Email Address", "field_type": "email", "placeholder": "john@example.com"},
            {"name": "address", "label": "Shipping Address", "field_type": "textarea", "placeholder": "Street, City, ZIP, Country"},
        ],
        submit_label="Continue to Payment →",
        callback_data="checkout:address",
        text=f"Order Total: ${total:.2f}\n\nPlease enter your shipping details:",
    )


@bot.on_callback("checkout:address")
async def cb_address_done(contact, callback):
    cart = user_carts.get(contact.id, [])
    total = sum(float(PRODUCTS[pid]["price"]) for pid in cart if pid in PRODUCTS)

    pending_payment[contact.id] = {
        "cart": list(cart),
        "total": total,
        "shipping": callback.form_data,
    }

    await bot.send_inline_keyboard(
        contact.id,
        f"💳  Choose Payment Method\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"Order Total:  ${total:.2f}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"Select how you'd like to pay:",
        [
            [{"text": "₿ Crypto (ETH / USDT / BTC)", "callback_data": "pay:crypto"}],
            [{"text": "🏦 Bank Transfer", "callback_data": "pay:bank"}],
            [{"text": "⬅ Back to Cart", "callback_data": "menu:cart"}],
        ],
    )


# ═══════════════════════════════════════════════════════════════════════════════
#  CRYPTO PAYMENT
# ═══════════════════════════════════════════════════════════════════════════════

@bot.on_callback("pay:crypto")
async def cb_pay_crypto(contact, callback):
    info = pending_payment.get(contact.id)
    if not info:
        await bot.send_text(contact.id, "No pending order. Start from cart.")
        return

    await bot.send_inline_keyboard(
        contact.id,
        f"Select Cryptocurrency\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"Total:  ${info['total']:.2f}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"Choose which coin to pay with:",
        [
            [{"text": "Ξ  Ethereum (ETH)", "callback_data": "pay:coin:ETH"}],
            [{"text": "₮  Tether (USDT)", "callback_data": "pay:coin:USDT"}],
            [{"text": "₿  Bitcoin (BTC)", "callback_data": "pay:coin:BTC"}],
            [{"text": "⬅ Back", "callback_data": "checkout:address"}],
        ],
    )


@bot.on_callback("pay:coin:*")
async def cb_pay_coin(contact, callback):
    coin = callback.data.split(":")[2]
    info = pending_payment.get(contact.id)
    if not info:
        await bot.send_text(contact.id, "No pending order.")
        return

    wallet = WALLETS.get(coin)
    if not wallet:
        await bot.send_text(contact.id, "Unsupported coin.")
        return

    total = info["total"]

    if coin == "ETH":
        crypto_amount = f"{total / 3200:.6f}"
        network_name = "Ethereum (ERC-20)"
    elif coin == "USDT":
        crypto_amount = f"{total:.2f}"
        network_name = "Ethereum (ERC-20)"
    elif coin == "BTC":
        crypto_amount = f"{total / 67000:.8f}"
        network_name = "Bitcoin"
    else:
        crypto_amount = str(total)
        network_name = coin

    await bot.send_inline_keyboard(
        contact.id,
        f"💰  {coin} Payment\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"Amount:  {crypto_amount} {coin}\n"
        f"Network:  {network_name}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"Send to this address:\n\n"
        f"  {wallet}\n\n"
        f"⚠  Copy address carefully.\n"
        f"After sending, tap 'I Have Paid'.",
        [
            [{"text": "✅ I Have Paid", "callback_data": f"paid:crypto:{coin}"}],
            [{"text": "⬅ Choose Different Coin", "callback_data": "pay:crypto"}],
        ],
    )


# ═══════════════════════════════════════════════════════════════════════════════
#  BANK TRANSFER PAYMENT
# ═══════════════════════════════════════════════════════════════════════════════

@bot.on_callback("pay:bank")
async def cb_pay_bank(contact, callback):
    info = pending_payment.get(contact.id)
    if not info:
        await bot.send_text(contact.id, "No pending order.")
        return

    await bot.send_inline_keyboard(
        contact.id,
        f"{BANK_DETAILS}\n\n"
        f"Amount Due:  ${info['total']:.2f}\n\n"
        f"Reference: DS-{uuid.uuid4().hex[:8].upper()}\n"
        f"(Include this reference in transfer description)",
        [
            [{"text": "✅ I Have Paid", "callback_data": "paid:bank:transfer"}],
            [{"text": "⬅ Choose Different Method", "callback_data": "checkout:address"}],
        ],
    )


# ═══════════════════════════════════════════════════════════════════════════════
#  PAYMENT CONFIRMATION & ORDER CREATION
# ═══════════════════════════════════════════════════════════════════════════════

@bot.on_callback("paid:*")
async def cb_paid(contact, callback):
    parts = callback.data.split(":")
    method = parts[1]
    coin = parts[2] if len(parts) > 2 else ""
    payment_label = f"Crypto ({coin})" if method == "crypto" else "Bank Transfer"

    info = pending_payment.pop(contact.id, None)
    if not info:
        await bot.send_text(contact.id, "No pending order found.")
        return

    order_id = f"DS-{uuid.uuid4().hex[:8].upper()}"
    order = Order(
        order_id=order_id,
        contact_id=contact.id,
        items=list(info["cart"]),
        total=info["total"],
        payment_method=payment_label,
    )
    user_orders.setdefault(contact.id, []).append(order)
    user_carts[contact.id] = []

    lines = []
    for pid in order.items:
        p = PRODUCTS.get(pid)
        if p:
            lines.append(f"  • {p['title']}  —  ${p['price']}")

    items_str = "\n".join(lines)
    receipt_text = (
        f"✅  Order Confirmed!\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"Order ID:  {order.order_id}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"{items_str}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"Total:  ${order.total:.2f}\n"
        f"Payment:  {payment_label}\n"
        f"Status:  {order.status_text}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"We will verify payment and ship soon!"
    )

    await bot.send_receipt(
        contact.id,
        text=receipt_text,
        keyboard=[
            [{"text": "📦 Track Order", "callback_data": f"track:{order.order_id}"}],
            [{"text": "🛍 Continue Shopping", "callback_data": "menu:main"}],
        ],
    )


# ═══════════════════════════════════════════════════════════════════════════════
#  ORDER TRACKING
# ═══════════════════════════════════════════════════════════════════════════════

@bot.on_callback("menu:orders")
@bot.on_command("orders")
async def cb_orders(contact, *_):
    orders = user_orders.get(contact.id, [])
    if not orders:
        await bot.send_inline_keyboard(
            contact.id,
            "📦  You have no orders yet.",
            [[{"text": "🛍 Start Shopping", "callback_data": "menu:main"}]],
        )
        return

    buttons = [
        [{"text": f"📦 {o.order_id}  —  {o.status_text}", "callback_data": f"track:{o.order_id}"}]
        for o in reversed(orders[-10:])
    ]
    buttons.append([{"text": "🏠 Menu", "callback_data": "menu:main"}])

    await bot.send_inline_keyboard(
        contact.id,
        f"📦  Your Orders ({len(orders)})\n\nTap an order to see details:",
        buttons,
    )


@bot.on_callback("track:*")
async def cb_track_order(contact, callback):
    oid = callback.data.split(":", 1)[1]
    orders = user_orders.get(contact.id, [])
    order = next((o for o in orders if o.order_id == oid), None)

    if not order:
        await bot.send_text(contact.id, f"Order {oid} not found.")
        return

    items_text = "\n".join(
        f"  • {PRODUCTS[pid]['title']}"
        for pid in order.items
        if pid in PRODUCTS
    )

    progress = order.progress_bar()

    await bot.send_inline_keyboard(
        contact.id,
        f"📦  Order  {order.order_id}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"{items_text}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"Total:  ${order.total:.2f}\n"
        f"Payment:  {order.payment_method}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📍 Status:  {order.status_text}\n\n"
        f"{progress}",
        [
            [{"text": "🔄 Refresh Status", "callback_data": f"track:{oid}"}],
            [{"text": "📦 All Orders", "callback_data": "menu:orders"}],
            [{"text": "🏠 Menu", "callback_data": "menu:main"}],
        ],
    )


# ═══════════════════════════════════════════════════════════════════════════════
#  HELP & COMMANDS
# ═══════════════════════════════════════════════════════════════════════════════

@bot.on_callback("menu:help")
@bot.on_command("help")
async def cb_help(contact, *_):
    await bot.send_inline_keyboard(
        contact.id,
        "❓  DarkStore Help\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "Commands:\n"
        "  /start  —  Main menu\n"
        "  /cart   —  View cart\n"
        "  /orders —  Track orders\n"
        "  /help   —  This help\n\n"
        "How to shop:\n"
        "1️⃣  Browse a category\n"
        "2️⃣  Tap a product for details\n"
        "3️⃣  Add to Cart or Buy Now\n"
        "4️⃣  Checkout → fill address\n"
        "5️⃣  Pay with Crypto or Bank\n"
        "6️⃣  Track your order\n\n"
        "Payment:\n"
        "  • Crypto: ETH, USDT, BTC\n"
        "  • Bank Transfer",
        [
            [{"text": "🛍 Start Shopping", "callback_data": "menu:main"}],
        ],
    )


@bot.on_callback("menu:main")
async def cb_main(contact, callback):
    await send_main_menu(contact.id)


# ═══════════════════════════════════════════════════════════════════════════════
#  FALLBACK
# ═══════════════════════════════════════════════════════════════════════════════

@bot.on_message
async def fallback(contact, text):
    query = text.lower()

    for pid, p in PRODUCTS.items():
        if query in p["title"].lower():
            await cb_view_product(contact, type("CB", (), {"data": f"view:{pid}"})())
            return

    for key, cat in CATEGORIES.items():
        if query in cat["label"].lower() or query == key:
            await cb_category(contact, type("CB", (), {"data": f"cat:{key}"})())
            return

    await bot.send_inline_keyboard(
        contact.id,
        f"🤔  I couldn't find \"{text}\".\n\nTry browsing our categories:",
        [
            [
                {"text": "👟 Shoes", "callback_data": "cat:shoes"},
                {"text": "⌚ Watches", "callback_data": "cat:watches"},
            ],
            [
                {"text": "👕 Shirts", "callback_data": "cat:shirts"},
                {"text": "🏀 Sports", "callback_data": "cat:sports"},
            ],
            [{"text": "🛒 My Cart", "callback_data": "menu:cart"}],
        ],
    )


# ═══════════════════════════════════════════════════════════════════════════════
#  RUN
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("Starting DarkStore Bot...")
    print("Categories: Shoes | Watches | Shirts | Sports")
    print("Payment: Crypto (ETH/USDT/BTC) + Bank Transfer")
    bot.run()
