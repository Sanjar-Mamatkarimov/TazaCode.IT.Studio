import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or os.getenv("TG_BOT_TOKEN") or os.getenv("BOT_TOKEN")
ADMIN_CHAT_IDS = {
    int(x.strip())
    for x in os.environ.get(
        "TG_ADMIN_CHAT_IDS",
        os.getenv("TELEGRAM_CHAT_ID") or os.getenv("TG_NOTIFY_CHAT_ID", ""),
    ).split(",")
    if x.strip()
}

dp = Dispatcher()


def status_keyboard(lead_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="В работе", callback_data=f"lead:{lead_id}:work"),
                InlineKeyboardButton(text="Закрыта", callback_data=f"lead:{lead_id}:done"),
            ]
        ]
    )


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(f"Chat ID: <code>{message.chat.id}</code>", parse_mode="HTML")


@dp.callback_query(F.data.startswith("lead:"))
async def on_lead_status(callback: CallbackQuery) -> None:
    if ADMIN_CHAT_IDS and callback.from_user.id not in ADMIN_CHAT_IDS:
        await callback.answer("Нет доступа", show_alert=True)
        return

    _, lead_id, action = callback.data.split(":", 2)
    label = "В работе" if action == "work" else "Закрыта"
    base_text = callback.message.text or ""
    updated = f"{base_text}\n\nСтатус: {label} (@{callback.from_user.username or callback.from_user.id})"

    await callback.message.edit_text(updated, reply_markup=None if action == "done" else status_keyboard(lead_id))
    await callback.answer(f"Статус: {label}")


async def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not configured")
    bot = Bot(token=BOT_TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
    