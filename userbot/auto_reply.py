from pyrogram import Client, filters
from config_reader import config

# Эти данные вы получили на my.telegram.org
API_ID = 39437986 
API_HASH = "44d54e74cb25aa5452fb835fd6878126"

userbot_app = Client(
    name="my_account",
    api_id=config.api_id,
    api_hash=config.api_hash,
    device_model="PrivezKo Manager",
    workdir="." # Сессия будет создаваться в корне проекта
)

@userbot_app.on_message(filters.private & ~filters.me & ~filters.bot)
async def handle_private(client, message):

    bot_link = "https://t.me/PrivezKo_bot"

    # Код автоответа (как мы писали ранее)
    try:
        await message.reply_text("👋 **Здравствуйте!**\n\n"
        "Я менеджер сервиса доставки. Чтобы ваш заказ был обработан быстрее "
        "и не затерялся в переписке, пожалуйста, оформите его через нашего бота:\n\n"
        f"👉 [ПЕРЕЙТИ В БОТА]({bot_link})\n\n"
        "Там можно указать адрес, прикрепить фото штрихкодов и составить список.")
    except Exception as e:
        print(f"Ошибка: {e}")