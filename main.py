import asyncio
import logging
import re
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.filters.command import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

import config, functions, dictionary

logger = logging.getLogger(__name__)

BOT_TOKEN = config.telegram_token

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


class AvgPriceStates(StatesGroup):
    choosing_state = State()
    entering_rooms = State()
    date_from = State()
    date_to = State()


def validate_date_format(date_str: str) -> bool:
    """Валідує формат дати YYYY-MM"""
    pattern = r'^\d{4}-\d{2}$'
    if not re.match(pattern, date_str):
        return False
    try:
        datetime.strptime(date_str, '%Y-%m')
        return True
    except ValueError:
        return False


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("Привіт! Бот працює!\n\n"
                        "Доступні команди:\n"
                        "/search_latest_ad - знайти останнє оголошення\n"
                        "/print_avg_price - розрахувати середню ціну")


@dp.message(Command("search_latest_ad"))
async def cmd_search_latest_ad(message: types.Message):
    try:
        await message.answer("🔍 Шукаю останнє оголошення...")
        await functions.send_latest_ad(message)
    except Exception as e:
        logger.error(f"Помилка при пошуку оголошення: {e}", exc_info=True)
        await message.answer("❌ Виникла помилка при пошуку оголошення. Спробуйте пізніше.")


@dp.message(Command("print_avg_price"))
async def cmd_print_avg_price(message: types.Message, state: FSMContext):
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="Вінницька"), types.KeyboardButton(text="Запорізька"),
             types.KeyboardButton(text="Київська")],
            [types.KeyboardButton(text="Львівська"), types.KeyboardButton(text="Одеська"),
             types.KeyboardButton(text="Дніпропетровська")]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    await message.answer("Оберіть область:", reply_markup=keyboard)
    await state.set_state(AvgPriceStates.choosing_state)


@dp.message(AvgPriceStates.choosing_state)
async def process_city(message: types.Message, state: FSMContext):
    state_name = message.text
    state_id = dictionary.STATE_MAP.get(state_name)

    if not state_id:
        await message.answer("Будь ласка, оберіть область зі списку!")
        return

    await state.update_data(state_id=state_id, state_name=state_name)

    await message.answer("Введіть початкову дату оголошень!\nНаприклад: 2025-05",
                         reply_markup=types.ReplyKeyboardRemove())
    await state.set_state(AvgPriceStates.date_from)


@dp.message(AvgPriceStates.date_from)
async def process_date_from(message: types.Message, state: FSMContext):
    date_from = message.text.strip()
    
    if not validate_date_format(date_from):
        await message.answer("❌ Невірний формат дати!\n"
                           "Введіть дату у форматі YYYY-MM (наприклад: 2025-05)")
        return
    
    await state.update_data(date_from=date_from)
    await message.answer("Введіть крайню дату оголошень!\nНаприклад: 2025-11")
    await state.set_state(AvgPriceStates.date_to)


@dp.message(AvgPriceStates.date_to)
async def process_date_to(message: types.Message, state: FSMContext):
    date_to = message.text.strip()
    
    if not validate_date_format(date_to):
        await message.answer("❌ Невірний формат дати!\n"
                           "Введіть дату у форматі YYYY-MM (наприклад: 2025-11)")
        return
    
    # Перевірка що date_to після date_from
    data = await state.get_data()
    date_from = data.get("date_from")
    if date_from and date_to < date_from:
        await message.answer("❌ Кінцева дата повинна бути пізніше початкової!")
        return
    
    await state.update_data(date_to=date_to)
    await message.answer("Введіть кількість кімнат (наприклад: 1, 2, 3):")
    await state.set_state(AvgPriceStates.entering_rooms)


@dp.message(AvgPriceStates.entering_rooms)
async def process_rooms(message: types.Message, state: FSMContext):
    try:
        rooms = int(message.text.strip())
    except ValueError:
        await message.answer("❌ Будь ласка, введіть ціле число.")
        return
    
    if rooms <= 0:
        await message.answer("❌ Кількість кімнат повинна бути більше 0!")
        return
    
    if rooms > 5:
        await message.answer("❌ Кількість кімнат не може бути більше 5!")
        return

    data = await state.get_data()
    state_id = data.get("state_id")
    state_name = data.get("state_name")
    date_from = data.get("date_from")
    date_to = data.get("date_to")

    try:
        await message.answer("📊 Розраховую середню ціну...")
        await functions.send_avg_price(message, state_id, state_name, rooms, date_from, date_to)
    except Exception as e:
        logger.error(f"Помилка при розрахунку середньої ціни: {e}", exc_info=True)
        await message.answer("❌ Виникла помилка при розрахунку середньої ціни. Спробуйте пізніше.")
    finally:
        await state.clear()


@dp.message()
async def echo_handler(message: types.Message):
    # Ігноруємо повідомлення якщо вони не є командами та не в стані FSM
    # Це запобігає конфліктам з іншими обробниками
    if message.text and message.text.startswith('/'):
        await message.answer("❓ Невідома команда. Використовуйте /start для списку команд.")
    else:
        # Якщо користувач не в стані FSM, просто ігноруємо повідомлення
        # або можемо показати підказку
        pass


async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
