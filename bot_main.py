from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config_reader import config # Используем ваш конфиг-ридер

# 1. Создаем объект бота
# .get_secret_value() нужен, если в конфиге используется SecretStr
bot = Bot(token=config.bot_token.get_secret_value())

# 2. Создаем диспетчер (обязательно называем его dp)
dp = Dispatcher(storage=MemoryStorage())

# 3. Подключаем роутеры из хендлеров
from handlers import start
dp.include_router(start.router)