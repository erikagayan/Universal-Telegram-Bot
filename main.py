import asyncio

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import settings
from scenarios.chat import router as chat_router
from scenarios.chat.llm import close as close_llm
from scenarios.welcome import router as welcome_router


dp = Dispatcher(storage=MemoryStorage())
dp.include_router(welcome_router)
dp.include_router(chat_router)


async def main() -> None:
    bot = Bot(token=settings.bot_token.get_secret_value())
    try:
        await dp.start_polling(bot)
    finally:
        await close_llm()


if __name__ == "__main__":
    asyncio.run(main())
