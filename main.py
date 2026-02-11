import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from collections import defaultdict
import os

TOKEN = os.getenv("TOKEN")

bot = Bot(TOKEN)
dp = Dispatcher()

current_round = {}
votes = defaultdict(dict)

def generate_keyboard():
    buttons = []
    for role in ["fuck", "marry", "kill"]:
        row = []
        for i in range(1, 4):
            row.append(
                InlineKeyboardButton(
                    text=f"{role.capitalize()} {i}",
                    callback_data=f"{role}_{i}"
                )
            )
        buttons.append(row)
    return InlineKeyboardMarkup(inline_keyboard=buttons)

@dp.message(Command("new_round"))
async def new_round(message: Message):
    member = await bot.get_chat_member(message.chat.id, message.from_user.id)
    if member.status not in ["administrator", "creator"]:
        return

    current_round["chat_id"] = message.chat.id
    await message.answer("Пришлите фото для раунда")

@dp.message(F.photo)
async def handle_photo(message: Message):
    if message.chat.id != current_round.get("chat_id"):
        return

    msg = await message.answer_photo(
        photo=message.photo[-1].file_id,
        caption="Раунд начался! Выберите:",
        reply_markup=generate_keyboard()
    )
    current_round["message_id"] = msg.message_id
    votes.clear()

@dp.callback_query()
async def vote_handler(callback: CallbackQuery):
    if callback.message.message_id != current_round.get("message_id"):
        return

    role, number = callback.data.split("_")
    user_id = callback.from_user.id

    if role in votes[user_id]:
        return

    if number in votes[user_id].values():
        return

    votes[user_id][role] = number
    await callback.answer()

@dp.message(Command("end_round"))
async def end_round(message: Message):
    member = await bot.get_chat_member(message.chat.id, message.from_user.id)
    if member.status not in ["administrator", "creator"]:
        return

    results = {
        "1": {"kiss": 0, "marry": 0, "kill": 0},
        "2": {"kiss": 0, "marry": 0, "kill": 0},
        "3": {"kiss": 0, "marry": 0, "kill": 0},
    }

    for user_vote in votes.values():
        for role, number in user_vote.items():
            results[number][role] += 1

    text = "Результаты:\n\n"
    for num, data in results.items():
        text += f"Человек {num}\n"
        text += f"Kiss: {data['kiss']}\n"
        text += f"Marry: {data['marry']}\n"
        text += f"Kill: {data['kill']}\n\n"

    await message.answer(text)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
