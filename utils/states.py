from aiogram.fsm.state import State, StatesGroup

class Registration(StatesGroup):
    waiting_for_phone = State()
    waiting_for_address = State()
    waiting_for_items = State()
    waiting_for_custom_store = State() # Добавьте эту строку