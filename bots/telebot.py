import asyncio
from io import BytesIO
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from dotenv import load_dotenv
from backend.main import Gemini_Bot  # Your updated class with database support
import logging

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


TOKEN = os.getenv("TELEGRAM_TOKEN") or os.getenv("Telebot")

bot = Bot(token=TOKEN)
dp = Dispatcher()

# /start handler
@dp.message(Command("start"))
async def start_handler(message: types.Message):
    await message.answer("Hi, I am NEET Exam Helper Bot 🤖\nUse /help to see what I can do!")

# /help handler
@dp.message(Command("help"))
async def help_handler(message: types.Message):
    await message.answer(
        "Hi, I am NEET Exam Helper Bot 🤖\n\n"
        "/help: for help\n"
        "/start: to Start the Bot\n"
        "/clear: to Clear Past Conversation"
    )

# /clear handler (Updated to clear messages for this user session if needed)
@dp.message(Command("clear"))
async def clear_handler(message: types.Message):
    from database.connection import BotDatabase
    db = BotDatabase()
    result_message = await asyncio.to_thread(db.clear, "telegram", message.from_user.id)
    await message.answer(result_message)
# Main message handler for text and media

@dp.message()
async def echo_handler(message: types.Message):
    media = {}
    try:
        if message.photo:
            attachment, kind, mime = message.photo[-1], "image", "image/jpeg"
        elif message.audio:
            attachment, kind, mime = message.audio, "audio", message.audio.mime_type or "audio/mpeg"
        elif message.document and message.document.mime_type == "application/pdf":
            attachment, kind, mime = message.document, "pdf", "application/pdf"
        else:
            attachment = None

        if attachment:
            buffer = BytesIO()
            await bot.download(attachment, destination=buffer)
            media[kind] = (buffer.getvalue(), mime)

        text = message.text or message.caption
        if not text and not media:
            await message.answer("Please send text, a photo, audio or a PDF.")
            return

        response = await asyncio.to_thread(
            Gemini_Bot().generate,
            platform_user_id=message.from_user.id,
            platform="Telegram",
            username=message.from_user.full_name,
            text=text,
            **media,
        )
        await message.answer(response)
    except Exception:
        logger.exception("Error processing Telegram message")
        await message.answer("Sorry, I ran into an error processing that request.")


async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())