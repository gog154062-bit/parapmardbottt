import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

TOKEN = "8856749159:AAEBCg8s8OVsjz1hqIrrKM9DFAmf1jTthrw"

bot = Bot(token=TOKEN)
dp = Dispatcher()

active_users = {}

# 1. ОБЫЧНОЕ ДОБАВЛЕНИЕ
@dp.message(lambda message: message.new_chat_members)
async def welcome_new_member(message: types.Message):
    for member in message.new_chat_members:
        if member.id != bot.id:
            await message.answer("privet ynger jann⚡️")

# 1Б. РЕАГИРОВАНИЕ НА ПРИНЯТЫЕ ЗАЯВКИ
@dp.chat_join_request()
async def welcome_approved_member(update: types.ChatJoinRequest):
    await bot.send_message(chat_id=update.chat.id, text="privet ynger jann⚡️")

# 2. ПРОЩАНИЕ ПРИ ВЫХОДЕ ИЗ ГРУППЫ
@dp.message(lambda message: message.left_chat_member)
async def goodbye_member(message: types.Message):
    if message.left_chat_member.id != bot.id:
        await message.answer("paka👋")

# 3. ОСНОВНАЯ ЛОГИКА
@dp.message()
async def track_and_sbor(message: types.Message):
    if not message.text:
        return

    user_text = message.text.strip().lower()

    # СРАЗУ ПРОВЕРЯЕМ НА КАСТОМНЫЕ ПРИВЕТСТВИЯ
    if user_text in ["barev dzez", "barlus dzez", "baryor dzez"]:
        await message.answer("barlus ynger jan⚡️")
        return

    # ТРЕКИНГ ПОЛЬЗОВАТЕЛЕЙ ДЛЯ СБОРА
    chat_id = message.chat.id
    user_id = message.from_user.id
    username = message.from_user.username
    full_name = message.from_user.full_name

    if message.chat.type in ["group", "supergroup"]:
        if chat_id not in active_users:
            active_users[chat_id] = {}
        
        # Если есть юзернейм — берем его. Если нет — делаем скрытую ссылку по ID, чтобы тег работал!
        if username:
            active_users[chat_id][user_id] = f"@{username}"
        else:
            # Форматируем имя как ссылку на профиль
            active_users[chat_id][user_id] = f'<a href="tg://user?id={user_id}">{full_name}</a>'

    # ПРОВЕРКА НА ОБЩИЙ СБОР
    if user_text == "obshi hvaqveq saxt":
        if chat_id not in active_users or not active_users[chat_id]:
            await message.answer("Я еще никого не запомнил. Пусть пацаны черканут по сообщению в чат!")
            return

        mentions = " ".join(active_users[chat_id].values())
        
        # Включаем parse_mode="HTML", чтобы Telegram понял наши ссылки для челов без юзернеймов
        await message.answer(
            f"‼️ekeq mi pyanov zbaxvenq‼️\n\n{mentions}", 
            parse_mode="HTML"
        )
        return

async def main():
    print("БОТ ЗАПУЩЕН И ГОТОВ К РАБОТЕ! (Теги без юзернеймов починены)")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

