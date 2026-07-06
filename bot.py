import asyncio
import sqlite3
from datetime import datetime
from aiogram import Bot, Dispatcher, types, F
from aiogram.enums import ParseMode

TOKEN = "8856749159:AAEBCg8s8OVsjz1hqIrrKM9DFAmf1jTthrw"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# === РАБОТА С БАЗОЙ ДАННЫХ ===
DB_NAME = "bot_users.db"

def init_db():
    """Создает таблицу с поддержкой ежедневного счетчика"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            chat_id INTEGER,
            user_id INTEGER,
            mention TEXT,
            message_count INTEGER DEFAULT 0,
            last_date TEXT,
            PRIMARY KEY (chat_id, user_id)
        )
    ''')
    
    # На случай, если старая таблица уже была создана, добавим колонку для даты безопасно
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN last_date TEXT")
    except sqlite3.OperationalError:
        pass
        
    conn.commit()
    conn.close()

def save_and_increment_user(chat_id: int, user_id: int, mention: str):
    """Обновляет тег и увеличивает счетчик сообщений с учетом текущего дня"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Получаем сегодняшнюю дату в формате 'YYYY-MM-DD'
    today_str = datetime.now().strftime("%Y-%m-%d")
    
    # Проверяем, есть ли уже юзер и какая у него была дата
    cursor.execute('SELECT message_count, last_date FROM users WHERE chat_id = ? AND user_id = ?', (chat_id, user_id))
    row = cursor.fetchone()
    
    if row is None:
        # Абсолютно новый пользователь для бота
        new_count = 1
    else:
        old_count, last_date = row
        if last_date == today_str:
            # Тот же день — увеличиваем счетчик
            new_count = old_count + 1
        else:
            # Новый день — сбрасываем счетчик в 1
            new_count = 1
            
    cursor.execute('''
        INSERT OR REPLACE INTO users (chat_id, user_id, mention, message_count, last_date)
        VALUES (?, ?, ?, ?, ?)
    ''', (chat_id, user_id, mention, new_count, today_str))
    
    conn.commit()
    conn.close()
    return new_count

def get_active_users(chat_id: int) -> list:
    """Получает список всех тегов для конкретного чата"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT mention FROM users WHERE chat_id = ?', (chat_id,))
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]


# === ХЭНДЛЕРЫ ===

# 1. ОБЫЧНОЕ ДОБАВЛЕНИЕ В ЧАТ
@dp.message(F.new_chat_members)
async def welcome_new_member(message: types.Message):
    for member in message.new_chat_members:
        if member.id != bot.id:
            await message.answer("privet ynger jann⚡️")

# 1Б. РЕАГИРОВАНИЕ НА ПРИНЯТЫЕ ЗАЯВКИ
@dp.chat_join_request()
async def welcome_approved_member(update: types.ChatJoinRequest):
    await bot.send_message(chat_id=update.chat.id, text="privet ynger jann⚡️")

# 2. ПРОЩАНИЕ ПРИ ВЫХОДЕ ИЗ ГРУППЫ
@dp.message(F.left_chat_member)
async def goodbye_member(message: types.Message):
    if message.left_chat_member.id != bot.id:
        await message.answer("paka👋")

# 3. ОСНОВНАЯ ЛОГИКА
@dp.message(F.text)
async def track_and_sbor(message: types.Message):
    user_text = message.text.strip().lower()

    # СРАЗУ ПРОВЕРЯЕМ НА КАСТОМНЫЕ ПРИВЕТСТВИЯ
    if user_text in ["barev dzez", "barlus dzez", "baryor dzez"]:
        await message.answer("barlus ynger jan⚡️")
        return

    chat_id = message.chat.id
    user_id = message.from_user.id
    username = message.from_user.username
    full_name = message.from_user.full_name

    # Генерируем красивое упоминание юзера
    if username:
        mention = f"@{username}"
    else:
        mention = f'<a href="tg://user?id={user_id}">{full_name}</a>'

    # ТРЕКИНГ И СЧЕТЧИК (только для групп)
    current_user_count = 0
    if message.chat.type in ["group", "supergroup"]:
        current_user_count = save_and_increment_user(chat_id, user_id, mention)

    # ПРОВЕРКА НА КОМАНДУ АКТИВНОСТИ
    if user_text in ["aktiv", "activ"]:
        if message.chat.type not in ["group", "supergroup"]:
            await message.answer("Эта команда работает только в группах!")
            return
            
        # Выводим текст по твоему формату
        await message.answer(
            f"user {mention} aysorva qo gracneri qanakn e: <b>{current_user_count}</b>",
            parse_mode=ParseMode.HTML
        )
        return

    # ПРОВЕРКА НА ОБЩИЙ СБОР
    if user_text == "obshi hvaqveq saxt":
        users_list = get_active_users(chat_id)
        
        if not users_list:
            await message.answer("Я еще никого не запомнил. Пусть пацаны черканут по сообщению в чат!")
            return

        mentions = " ".join(users_list)
        
        await message.answer(
            f"‼️ekeq mi pyanov zbaxvenq‼️\n\n{mentions}", 
            parse_mode=ParseMode.HTML
        )

async def main():
    init_db()
    print("БАЗА ДАННЫХ С НАСТРОЙКОЙ ДНЕЙ ГОТОВА! БОТ ЗАПУЩЕН!")
    
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
