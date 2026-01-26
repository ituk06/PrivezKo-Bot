from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def order_process_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="💬 Добавить комментарий")],
            [KeyboardButton(text="🏬 Выбрать другой магазин")],
            [KeyboardButton(text="❌ Отменить заказ")], # Новая кнопка
            [KeyboardButton(text="✅ Завершить и отправить заказ")]
        ],
        resize_keyboard=True
    )

def main_menu_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📝 Сделать заказ")],
            [KeyboardButton(text="👤 Профиль")]
        ],
        resize_keyboard=True
    )