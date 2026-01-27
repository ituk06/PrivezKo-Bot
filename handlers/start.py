import os
import re
from aiogram import Router, types, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InputMediaPhoto, FSInputFile, ReplyKeyboardRemove

# Ваши модули
from utils.states import Registration
from keyboards.register_kb import contact_kb
from keyboards.order_kb import order_process_kb
from keyboards.main_kb import main_menu_kb
from database.requests import add_user, get_pickup_points, get_user_data, delete_user


# ВСТАВЬТЕ ВАШ ID ИЗ @userinfobot
#ADMIN_IDS = [2077018827,1063348277] #основа
ADMIN_IDS = [-1003769670070] #тест

router = Router()

# --- КОНСТАНТЫ (ТЕКСТЫ) ---

TERMS_TEXT = (
    "👋 **Добро пожаловать в сервис доставки!**\n\n"
    "📝 **Как сделать заказ:**\n"
    "1. Нажмите кнопку «📝 Сделать заказ» в меню.\n"
    "2. Выберите нужный магазин или введите свой.\n"
    "3. Присылайте названия товаров по одному или фото штрихкодов.\n"
    "4. Если нужно, добавьте комментарий.\n"
    "5. Нажмите «Завершить и отправить заказ».\n\n\n"
    "📜 **Пользовательское соглашение**\n\n"
    "1. **Оплата товара** осуществляется по выданному чеку — наличными или путём банковского перевода.\n"
    "2. При заказе на сумму свыше **5 000 рублей** требуется предоплата в размере **50%** от стоимости товара.\n"
    "3. Мы **не несём ответственности** за качество продукции, приобретённой через маркетплейсы **Wildberries** и **OZON**.\n"
    "4. Доставка товаров, масса которых превышает **5 кг**, с маркетплейсов **Wildberries** и **OZON** **не осуществляется**.\n"
    "5. В случае **отказа от получения оплаченного товара** без увазительной причины клиент заносится в **чёрный список**.\n"
    "6. Передача товара производится **только лично в руки** заказчику или уполномоченному им лицу.\n"
    "7. Продукция, содержащая **алкоголь или табак**, передаётся исключительно **совершеннолетним лицам** (18+)."
)

# --- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ---

def normalize_phone(phone_text: str):
    digits = re.sub(r'\D', '', phone_text)
    if len(digits) == 11 and digits.startswith('8'):
        digits = '7' + digits[1:]
    if len(digits) == 10:
        digits = '7' + digits
    return digits

def is_valid_phone(phone_digits: str):
    return len(phone_digits) == 11 and phone_digits.startswith('7')

async def get_points_markup():
    points = await get_pickup_points()
    builder = InlineKeyboardBuilder()
    if points:
        for p_id, name in points:
            builder.button(text=str(name), callback_data=f"point_{p_id}")
    builder.button(text="➕ Другое", callback_data="point_other")
    builder.adjust(2)
    return builder.as_markup()

# --- ОСНОВНЫЕ ХЕНДЛЕРЫ ---

@router.message(CommandStart())
@router.message(F.text == "🛍 Сделать новый заказ")
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    
    # 1. Приветствие
    image_path = os.path.join("assets", "welcome.jpg")
    welcome_caption = "👋 **Добро пожаловать!**\nНиже представлены правила нашего сервиса."
    
    if os.path.exists(image_path):
        photo = FSInputFile(image_path)
        await message.answer_photo(photo=photo, caption=welcome_caption, parse_mode="Markdown")
    else:
        await message.answer(welcome_caption)

    # 2. Правила
    terms_msg = await message.answer(TERMS_TEXT, parse_mode="Markdown")
    try:
        await terms_msg.pin(disable_notification=True)
    except:
        pass

    # 3. ВСЕГДА ПЕРЕХОДИМ К ВВОДУ НОМЕРА (Для теста и обновления данных)
    await message.answer(
        "Для продолжения регистрации (или подтверждения данных) отправьте ваш номер телефона:",
        reply_markup=contact_kb()
    )
    await state.set_state(Registration.waiting_for_phone)

@router.message(Command("reset"))
async def cmd_reset(message: types.Message, state: FSMContext):
    await delete_user(message.from_user.id)
    await state.clear()
    await message.answer("♻️ Регистрация сброшена. Напишите /start", reply_markup=ReplyKeyboardRemove())

@router.message(F.text == "👤 Профиль")
@router.message(Command("profile"))
async def show_profile(message: types.Message):
    user_data = await get_user_data(message.from_user.id)
    if user_data:
        await message.answer(
            f"👤 **Ваш профиль:**\n📱 Номер: +{user_data[0]}\n📍 Адрес: {user_data[1]}\n\nДля изменения введите /reset"
        )
    else:
        await message.answer("Вы еще не зарегистрированы. Нажмите /start")

@router.message(F.text == "❓ Помощь")
@router.message(Command("help"))
async def help_command(message: types.Message):
    help_text = (
        "📖 **Инструкция по использованию бота:**\n\n"
        "1️⃣ **Начало:** Нажмите кнопку «🛍 Сделать новый заказ».\n"
        "2️⃣ **Регистрация:** Если вы впервые, бот попросит ваш номер телефона и адрес для доставки. Это нужно сделать только один раз.\n"
        "3️⃣ **Выбор магазина:** Выберите магазин из списка или нажмите «➕ Другое», чтобы ввести название вручную.\n"
        "4️⃣ **Сбор корзины:** Присылайте названия товаров текстом (например: *Молоко 2.5%, 1 пакет*) или отправляйте фото штрихкодов.\n"
        "5️⃣ **Несколько магазинов:** Если нужны товары из другого места, нажмите «🏬 Выбрать другой магазин» и продолжайте список.\n"
        "6️⃣ **Завершение:** Нажмите «✅ Завершить и отправить заказ». Менеджер получит ваш список и свяжется с вами для уточнения деталей.\n\n"
        "⚠️ **Важно:** Мы работаем ежедневно с 11:00 до 23:00.\n\n"
        "🆘 **Возникли проблемы?**\n"
        "Если бот работает некорректно или у вас есть спецзаказ, свяжитесь с нами:\n"
        "📞 Тел: +79875855507"
    )
    
    await message.answer(help_text, parse_mode="Markdown")

# --- ПРОЦЕСС РЕГИСТРАЦИИ ---

@router.message(Registration.waiting_for_phone)
async def process_phone(message: types.Message, state: FSMContext):
    raw_phone = message.contact.phone_number if message.contact else message.text
    if not raw_phone:
        await message.answer("Пожалуйста, отправьте номер кнопкой или введите текстом с 8.")
        return
        
    phone = normalize_phone(raw_phone)
    if not is_valid_phone(phone):
        await message.answer("❌ Ошибка. Введите 11 цифр, начиная с 8:")
        return
        
    await state.update_data(phone=phone)
    await message.answer("Введите ваш домашний адрес (улица, дом, кв) для доставки:", reply_markup=ReplyKeyboardRemove())
    await state.set_state(Registration.waiting_for_address)

@router.message(Registration.waiting_for_address)
async def process_base_address(message: types.Message, state: FSMContext):
    if not message.text:
        await message.answer("Пожалуйста, введите адрес текстом.")
        return
        
    # Собираем данные из памяти (FSM)
    data = await state.get_data()
    phone = data.get('phone')
    
    try:
        # 1. Пробуем записать в базу данных
        # Убедитесь, что в requests.py функция add_user принимает именно эти аргументы
        await add_user(
            tg_id=message.from_user.id, 
            phone=phone, 
            address=message.text, 
            username=message.from_user.username
        )
        
        # 2. Если запись прошла успешно, подтверждаем
        await message.answer("Регистрация завершена! 🎉", reply_markup=main_menu_kb())
        
        # 3. СРАЗУ выдаем выбор магазина (инлайн-кнопки)
        markup = await get_points_markup()
        await message.answer(
            "Теперь выберите магазин, из которого нужно привезти товары:", 
            reply_markup=markup
        )
        
        # 4. Переводим в состояние ожидания выбора товаров
        await state.set_state(Registration.waiting_for_items)
        
    except Exception as e:
        # Если здесь произошла ошибка — мы увидим её в консоли
        print(f"КРИТИЧЕСКАЯ ОШИБКА ПРИ РЕГИСТРАЦИИ: {e}")
        await message.answer(
            "❌ Произошла ошибка при сохранении данных в базу.\n"
            "Попробуйте еще раз или напишите /start"
        )
# --- ЛОГИКА ЗАКАЗА ---

@router.message(F.text == "📝 Сделать заказ")
async def start_order_btn(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Из какого магазина нужно привезти товары?", reply_markup=await get_points_markup())
    await state.set_state(Registration.waiting_for_items)

@router.callback_query(Registration.waiting_for_items, F.data.startswith("point_"))
async def select_store_callback(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    # ВАЖНО: сохраняем старый словарь, если он уже есть!
    current_order_dict = data.get('order_dict', {}) 

    if callback.data == "point_other":
        await callback.message.answer("Введите название магазина вручную:")
        await state.set_state(Registration.waiting_for_custom_store)
        await callback.answer()
        return
    
    # Ищем название магазина по кнопке
    store_name = ""
    for row in callback.message.reply_markup.inline_keyboard:
        for button in row:
            if button.callback_data == callback.data:
                store_name = button.text

    # Обновляем ТОЛЬКО текущую точку, order_dict передаем старый
    await state.update_data(
        current_point=store_name, 
        order_dict=current_order_dict 
    )

    await callback.message.answer(
        f"🏬 Магазин изменен на: **{store_name}**\n"
        f"Добавляйте товары. (В списке уже магазинов: {len(current_order_dict)})",
        reply_markup=order_process_kb()
    )
    await callback.answer()

@router.message(Registration.waiting_for_custom_store, F.text)
async def process_custom_store_name(message: types.Message, state: FSMContext):
    data = await state.get_data()
    current_order_dict = data.get('order_dict', {}) # Не забываем про старые данные!

    store_name = message.text
    await state.update_data(
        current_point=store_name, 
        order_dict=current_order_dict
    )
    
    await message.answer(
        f"🏬 Вы ввели магазин: **{store_name}**\nПрисылайте товары:", 
        reply_markup=order_process_kb()
    )
    await state.set_state(Registration.waiting_for_items)

@router.message(Registration.waiting_for_items)
async def collect_items(message: types.Message, state: FSMContext):

    if message.text == "❓ Помощь":
        help_text = "📖 **Инструкция...**"
        await message.answer(help_text, parse_mode="Markdown")
        return # Важно остановить выполнение функции здесь
    
    # 1. Сначала извлекаем ВСЕ текущие данные из памяти
    data = await state.get_data()
    
    # Извлекаем текущий магазин, список всех заказов и флаг комментария
    current_store = data.get('current_point')
    order_dict = data.get('order_dict', {})  # Если пусто, создаем новый словарь
    waiting_for_comment = data.get('waiting_for_comment', False)

    # 2. Обработка системных кнопок
    if message.text == "❌ Отменить заказ":
        await state.clear()
        await message.answer("Заказ отменен. 🗑", reply_markup=main_menu_kb())
        return
        
    if message.text == "🏬 Выбрать другой магазин":
        # Просто вызываем список магазинов, не очищая order_dict
        await message.answer("Выберите следующий магазин:", reply_markup=await get_points_markup())
        return
        
    if message.text == "💬 Добавить комментарий":
        await message.answer("Напишите комментарий к заказу:")
        await state.update_data(waiting_for_comment=True)
        return
        
    if message.text == "✅ Завершить и отправить заказ":
        await send_final_order(message, state)
        return

    # 3. Если бот ждал ввод комментария
    if waiting_for_comment:
        await state.update_data(comment=message.text, waiting_for_comment=False)
        await message.answer("✅ Комментарий сохранен", reply_markup=order_process_kb())
        return

    # 4. Проверка: выбран ли магазин
    if not current_store:
        await message.answer("Сначала выберите магазин!", reply_markup=await get_points_markup())
        return

    # 5. ЗАПИСЬ ТОВАРА (Ключевой момент)
    # Если этого магазина еще нет в словаре, создаем для него структуру
    if current_store not in order_dict:
        order_dict[current_store] = {'items': [], 'photos': []}

    if message.photo:
        order_dict[current_store]['photos'].append(message.photo[-1].file_id)
        await message.answer(f"📸 Фото добавлено в список **{current_store}**")
    elif message.text:
        order_dict[current_store]['items'].append(message.text)
        await message.answer(f"➕ Добавлено в **{current_store}**")
    
    # 6. Сохраняем ОБНОВЛЕННЫЙ словарь обратно в состояние
    await state.update_data(order_dict=order_dict)

async def send_final_order(message: types.Message, state: FSMContext):
    data = await state.get_data()
    order_dict = data.get('order_dict', {})
    comment = data.get('comment', "Нет")
    
    if not order_dict:
        await message.answer("Список товаров пуст!")
        return

    user_data = await get_user_data(message.from_user.id)
    full_items_text = ""
    all_photos = []

    # Проходим циклом по всем магазинам в заказе
    for store, content in order_dict.items():
        items = content.get('items', [])
        photos = content.get('photos', [])
        
        # Формируем текстовый список товаров
        items_str = "\n".join([f"  • {i}" for i in items]) if items else "  (фото)"
        full_items_text += f"\n🏬 **{store}**:\n{items_str}\n"
        
        # ДОБАВЛЯЕМ фото текущего магазина в общий список всех фото заказа
        all_photos.extend(photos)

    order_report = (
        f"📦 **НОВЫЙ ЗАКАЗ**\n━━━━━━━━━━━━━━━\n"
        f"👤 Клиент: @{message.from_user.username or 'скрыто'}\n"
        f"📱 Тел: +{user_data[0]}\n📍 Адрес: {user_data[1]}\n"
        f"━━━━━━━━━━━━━━━\n{full_items_text}\n"
        f"💬 **Комментарий:** {comment}\n━━━━━━━━━━━━━━━"
    )

    try:
        for admin_id in ADMIN_IDS:
            try:
                # Отправляем текст заказа с поддержкой разметки Markdown
                await message.bot.send_message(
                    admin_id, 
                    order_report, 
                    parse_mode='Markdown' # Чтобы **текст** был жирным
                )
                
                # Отправляем фото
                if all_photos:
                    from aiogram.types import InputMediaPhoto
                    for i in range(0, len(all_photos), 10):
                        chunk = all_photos[i:i + 10]
                        media = [InputMediaPhoto(media=p_id) for p_id in chunk]
                        await message.bot.send_media_group(admin_id, media=media)
            except Exception as e:
                print(f"Ошибка отправки на ID {admin_id}: {e}")

        await message.answer("✅ Заказ отправлен менеджерам!", reply_markup=main_menu_kb())
        await state.clear()
        
    except Exception as e:
        await message.answer("❌ Ошибка при формировании рассылки.")
        print(f"Общая ошибка: {e}")