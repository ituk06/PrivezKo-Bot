from database.models import async_session, User
from sqlalchemy import select, delete

async def add_user(tg_id, phone, address, username):
    async with async_session() as session:
        try:
            # Ищем пользователя
            user = await session.scalar(select(User).where(User.tg_id == tg_id))

            if not user:
                # Если нет — создаем
                new_user = User(tg_id=tg_id, phone=phone, address=address, username=username)
                session.add(new_user)
            else:
                # Если есть — обновляем
                user.phone = phone
                user.address = address
                user.username = username
            
            await session.commit()
            print(f"--- Пользователь {tg_id} успешно сохранен ---")
        except Exception as e:
            await session.rollback()
            print(f"!!! ОШИБКА ВНУТРИ add_user: {e}")
            raise e # Пробрасываем ошибку выше
        
async def get_user_data(tg_id):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))
        return [user.phone, user.address] if user else None

async def delete_user(user_id: int):
    async with async_session() as session:
        await session.execute(delete(User).where(User.tg_id == user_id))
        await session.commit()

async def get_pickup_points():
    return [
        (1, "Пятерочка"), (2, "Монеточка"), (3, "КрасноеБелое"), (4, "ГПТ"),
        (5, "Магнит"), (6, "Байрам"), (7, "Фармленд"), (8, "Аптека Вита"),
        (9, "Ozon"), (10, "Wildberries")
    ]