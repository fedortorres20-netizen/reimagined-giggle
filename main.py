import logging
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# Настройки
API_TOKEN = 'ВАШ_ТОКЕН_БОТА'
CHANNEL_ID = '@название_вашего_канала'  # Например, @my_crypto_channel
REWARD_AMOUNT = 50  # Сколько монет даем за подписку

logging.basicConfig(level=logging.INFO)
bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

# Имитация БД: {user_id: {'balance': 0, 'completed_tasks': []}}
users_db = {}

def get_user_data(user_id):
    if user_id not in users_db:
        users_db[user_id] = {'balance': 0, 'completed_tasks': []}
    return users_db[user_id]

@dp.message_handler(commands=['start'])
async def start_cmd(message: types.Message):
    get_user_data(message.from_user.id)
    await message.answer(
        "👋 Привет! Чтобы начать зарабатывать, подпишись на наш канал и нажми кнопку проверки.",
        reply_markup=get_tasks_keyboard()
    )

def get_tasks_keyboard():
    keyboard = InlineKeyboardMarkup(row_width=1)
    # Кнопка со ссылкой на канал
    url_button = InlineKeyboardButton(text="1. Подписаться на канал", url=f"https://t.me/{CHANNEL_ID.replace('@', '')}")
    # Кнопка для проверки
    check_button = InlineKeyboardButton(text="✅ Проверить подписку", callback_data="check_subs")
    keyboard.add(url_button, check_button)
    return keyboard

@dp.callback_query_handler(text="check_subs")
async def check_subscription(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    user_data = get_user_data(user_id)

    # Проверяем, не получал ли пользователь награду ранее
    if "sub_task" in user_data['completed_tasks']:
        await callback_query.answer("❌ Вы уже получили награду за это задание!", show_alert=True)
        return

    try:
        # Пытаемся получить статус пользователя в канале
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        
        # Статусы, которые означают, что пользователь подписан
        if member.status in ['member', 'administrator', 'creator']:
            # Начисляем монеты
            user_data['balance'] += REWARD_AMOUNT
            user_data['completed_tasks'].append("sub_task")
            
            await callback_query.message.answer(
                f"🎉 Отлично! Вы подписаны. Вам начислено {REWARD_AMOUNT} монет.\n"
                f"Ваш баланс: {user_data['balance']} 💰"
            )
            await callback_query.answer()
        else:
            await callback_query.answer("❌ Вы еще не подписались на канал!", show_alert=True)

    except Exception as e:
        logging.error(e)
        await callback_query.answer("⚠️ Ошибка: бот не является администратором канала или канал не найден.", show_alert=True)

@dp.message_handler(commands=['balance'])
async def balance_cmd(message: types.Message):
    balance = get_user_data(message.from_user.id)['balance']
    await message.answer(f"💰 Ваш баланс: {balance} монет.")

if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True)