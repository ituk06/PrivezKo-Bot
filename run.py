import asyncio
import logging
import sys
from database.models import async_main

# Настройка логирования
logging.basicConfig(level=logging.INFO)

async def main():
    await async_main()
    print("🚀 Инициализация системы...")

    # 1. Импортируем компоненты СТРОГО внутри async функции
    # Это предотвращает попытку Pyrogram создать loop при старте
    try:
        from bot_main import dp, bot
        from userbot.auto_reply import userbot_app
    except ImportError as e:
        logging.error(f"Ошибка импорта: {e}")
        return

    print("✅ Все компоненты загружены. Запуск...")

    try:
        # Запускаем бота и юзербота параллельно
        await asyncio.gather(
            dp.start_polling(bot),
            userbot_app.start()
        )
    except Exception as e:
        logging.error(f"Критическая ошибка при работе: {e}")
    finally:
        await bot.session.close()
        if userbot_app.is_connected:
            await userbot_app.stop()

if __name__ == "__main__":
    try:
        # Для Windows и Python 3.12+ это самый надежный способ запуска
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Работа остановлена пользователем")
        sys.exit(0)