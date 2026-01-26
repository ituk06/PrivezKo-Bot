from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def main_menu_kb():
    kb = [
        [KeyboardButton(text="🛍 Сделать новый заказ")],
        [KeyboardButton(text="📦 Мои заказы"), KeyboardButton(text="ℹ️ Помощь")]
    ]
    return ReplyKeyboardMarkup(
        keyboard=kb,
        resize_keyboard=True, # Делает кнопки компактными
        input_field_placeholder="Выберите действие"
    )