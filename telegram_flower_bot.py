"""
Telegram бот для продажи цветов в Николаеве
Установка: pip install python-telegram-bot
"""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import logging

# Настройка логирования
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# ВСТАВЬТЕ ВАШ ТОКЕН ОТ BOTFATHER
TOKEN = "ВАШ_ТОКЕН_ЗДЕСЬ"

# Каталог цветов
FLOWERS = {
    "mriya": {
        "name": "«Мрія»",
        "price": 1400,
        "description": "Чарівний букет для особливих моментів",
        "emoji": "✨"
    },
    "potsilunok": {
        "name": "«Поцілунок»",
        "price": 3800,
        "description": "25 троянд Голландія",
        "emoji": "💋"
    },
    "nizhnist": {
        "name": "«Ніжність»",
        "price": 1950,
        "description": "15 троянд Голландія · 120 грн/шт + упаковка",
        "emoji": "🌸"
    },
    "nathnennya": {
        "name": "«Натхнення»",
        "price": 1250,
        "description": "7 троянд Голландія · 150 грн/шт + упаковка",
        "emoji": "💫"
    },
    "vesnyanyi_bryz": {
        "name": "«Весняний бриз»",
        "price": 990,
        "description": "7 троянд Голландія · 120 грн/шт + упаковка",
        "emoji": "🌺"
    },
    "koroleva": {
        "name": "«Королева»",
        "price": 4000,
        "description": "25 троянд Голландія · 150 грн/шт + упаковка",
        "emoji": "👑"
    },
    "vesnyanyi_nastriy": {
        "name": "«Весняний настрій»",
        "price": 1750,
        "description": "25 тюльпанів · 70 грн/шт",
        "emoji": "🌷"
    },
    "snovydinnya": {
        "name": "«Сновидіння»",
        "price": 1200,
        "description": "Авторський букет",
        "emoji": "💭"
    },
    "melodiya": {
        "name": "«Мелодія»",
        "price": 1000,
        "description": "11 тюльпанів · 70 грн/шт + упаковка",
        "emoji": "🎵"
    },
    "rozheva_symfoniya": {
        "name": "«Рожева симфонія»",
        "price": 1900,
        "description": "19 троянд · Акція 100 грн/шт",
        "emoji": "🎀"
    },
    "tsukerka": {
        "name": "«Цукерка»",
        "price": 1200,
        "description": "15 тюльпанів · 70 грн/шт + упаковка",
        "emoji": "🍬"
    },
    "prystrast": {
        "name": "«Пристрасть»",
        "price": 7650,
        "description": "51 троянда Голландія · 150 грн/шт",
        "emoji": "❤️"
    }
}

# Данные для оплаты
PAYMENT_CARD = "4874 0700 1017 3605"
USDT_WALLET = "TCQfn14tbNirtZpd6ozaoNLUYC2VrwVTEr"
USDT_NETWORK = "Tron (TRC20)"

# Корзины пользователей
user_carts = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Главное меню"""
    keyboard = [
        [InlineKeyboardButton("🛍 Каталог квітів", callback_data="catalog")],
        [InlineKeyboardButton("🛒 Мій кошик", callback_data="cart")],
        [InlineKeyboardButton("💳 Способи оплати", callback_data="payment_info")],
        [InlineKeyboardButton("📞 Контакти", callback_data="contacts")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    text = (
        "🌸 <b>Вітаємо в квітковій крамниці!</b> 🌸\n\n"
        "📍 Миколаїв\n"
        "🚚 Доставка по місту\n"
        "💐 Свіжі квіти з Голландії\n\n"
        "Оберіть розділ:"
    )
    
    if update.message:
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='HTML')
    else:
        await update.callback_query.message.edit_text(text, reply_markup=reply_markup, parse_mode='HTML')

async def show_catalog(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Каталог"""
    query = update.callback_query
    await query.answer()
    
    keyboard = []
    for flower_id, flower in FLOWERS.items():
        button_text = f"{flower['emoji']} {flower['name']}"
        keyboard.append([InlineKeyboardButton(button_text, callback_data=f"view_{flower_id}")])
    
    keyboard.append([InlineKeyboardButton("« Назад", callback_data="main_menu")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.message.edit_text(
        "🌺 <b>Наш каталог:</b>\n\nОберіть букет:",
        reply_markup=reply_markup,
        parse_mode='HTML'
    )

async def view_flower(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Детали букета"""
    query = update.callback_query
    await query.answer()
    
    flower_id = query.data.replace("view_", "")
    flower = FLOWERS[flower_id]
    
    text = (
        f"{flower['emoji']} <b>{flower['name']}</b>\n\n"
        f"📝 {flower['description']}\n\n"
        f"💰 <b>{flower['price']} грн</b>"
    )
    
    keyboard = [
        [InlineKeyboardButton("➕ Додати до кошика", callback_data=f"add_{flower_id}")],
        [InlineKeyboardButton("« До каталогу", callback_data="catalog")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.message.edit_text(text, reply_markup=reply_markup, parse_mode='HTML')

async def add_to_cart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Добавить в корзину"""
    query = update.callback_query
    await query.answer("✅ Додано до кошика!")
    
    user_id = query.from_user.id
    flower_id = query.data.replace("add_", "")
    
    if user_id not in user_carts:
        user_carts[user_id] = {}
    
    if flower_id in user_carts[user_id]:
        user_carts[user_id][flower_id] += 1
    else:
        user_carts[user_id][flower_id] = 1
    
    await show_catalog(update, context)

async def show_cart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Корзина"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    if user_id not in user_carts or not user_carts[user_id]:
        keyboard = [[InlineKeyboardButton("« Назад", callback_data="main_menu")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.message.edit_text(
            "🛒 Кошик порожній\n\nДодайте товари з каталогу!",
            reply_markup=reply_markup
        )
        return
    
    cart_text = "🛒 <b>Ваш кошик:</b>\n\n"
    total = 0
    
    for flower_id, quantity in user_carts[user_id].items():
        flower = FLOWERS[flower_id]
        price = flower['price'] * quantity
        total += price
        cart_text += f"{flower['emoji']} {flower['name']} x{quantity} = {price} грн\n"
    
    cart_text += f"\n💰 <b>Разом: {total} грн</b>"
    
    keyboard = [
        [InlineKeyboardButton("✅ Оформити замовлення", callback_data="checkout")],
        [InlineKeyboardButton("🗑 Очистити", callback_data="clear_cart")],
        [InlineKeyboardButton("« Назад", callback_data="main_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.message.edit_text(cart_text, reply_markup=reply_markup, parse_mode='HTML')

async def clear_cart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Очистить корзину"""
    query = update.callback_query
    await query.answer("🗑 Кошик очищено")
    
    user_id = query.from_user.id
    user_carts[user_id] = {}
    
    await show_cart(update, context)

async def show_payment_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Способы оплаты"""
    query = update.callback_query
    await query.answer()
    
    text = (
        "💳 <b>Способи оплати:</b>\n\n"
        "📱 <b>1. Банківська картка:</b>\n"
        f"<code>{PAYMENT_CARD}</code>\n\n"
        "💰 <b>2. USDT (криптовалюта):</b>\n"
        f"Мережа: {USDT_NETWORK}\n"
        f"Гаманець: <code>{USDT_WALLET}</code>\n\n"
        "⚠️ Після оплати надішліть чек менеджеру"
    )
    
    keyboard = [[InlineKeyboardButton("« Назад", callback_data="main_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.message.edit_text(text, reply_markup=reply_markup, parse_mode='HTML')

async def checkout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Оформление заказа"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    username = query.from_user.username or query.from_user.first_name
    
    if user_id not in user_carts or not user_carts[user_id]:
        await query.message.edit_text("❌ Кошик порожній!")
        return
    
    order_text = "📦 <b>Ваше замовлення:</b>\n\n"
    total = 0
    
    for flower_id, quantity in user_carts[user_id].items():
        flower = FLOWERS[flower_id]
        price = flower['price'] * quantity
        total += price
        order_text += f"{flower['emoji']} {flower['name']} x{quantity} = {price} грн\n"
    
    order_text += f"\n💰 <b>Сума: {total} грн</b>"
    
    text = (
        "✅ <b>Дякуємо за замовлення!</b>\n\n"
        f"{order_text}\n\n"
        f"💳 <b>Оплата:</b>\n"
        f"Картка: <code>{PAYMENT_CARD}</code>\n"
        f"USDT: <code>{USDT_WALLET}</code>\n\n"
        "📞 Наступні кроки:\n"
        "1️⃣ Оплатіть\n"
        "2️⃣ Надішліть чек\n"
        "3️⃣ Вкажіть адресу доставки\n\n"
        "☎️ <b>+38 (099) 123-45-67</b>"
    )
    
    keyboard = [[InlineKeyboardButton("« Назад", callback_data="main_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.message.edit_text(text, reply_markup=reply_markup, parse_mode='HTML')
    
    user_carts[user_id] = {}

async def show_contacts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Контакты"""
    query = update.callback_query
    await query.answer()
    
    text = (
        "📞 <b>Наші контакти:</b>\n\n"
        "☎️ Телефон: <b>+38 (099) 123-45-67</b>\n"
        "📱 Viber/Telegram: <b>+38 (099) 123-45-67</b>\n\n"
        "📍 м. Миколаїв, вул. Соборна, 15\n\n"
        "🕐 Пн-Нд: 8:00 - 20:00\n\n"
        "🚚 Доставка - 100 грн\n"
        "Безкоштовна від 800 грн!"
    )
    
    keyboard = [[InlineKeyboardButton("« Назад", callback_data="main_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.message.edit_text(text, reply_markup=reply_markup, parse_mode='HTML')

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик кнопок"""
    query = update.callback_query
    
    handlers = {
        "main_menu": start,
        "catalog": show_catalog,
        "cart": show_cart,
        "clear_cart": clear_cart,
        "checkout": checkout,
        "payment_info": show_payment_info,
        "contacts": show_contacts
    }
    
    if query.data in handlers:
        await handlers[query.data](update, context)
    elif query.data.startswith("view_"):
        await view_flower(update, context)
    elif query.data.startswith("add_"):
        await add_to_cart(update, context)

def main():
    """Запуск бота"""
    application = Application.builder().token(TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    print("🤖 Бот запущено! Очікування повідомлень...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
