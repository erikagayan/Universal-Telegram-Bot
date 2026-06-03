from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import settings
from scenarios.approval import router as approval_router
from scenarios.chat import router as chat_router
from scenarios.support import router as support_router
from scenarios.welcome import router as welcome_router

bot = Bot(token=settings.bot_token.get_secret_value())
dp = Dispatcher(storage=MemoryStorage())
dp.include_router(welcome_router)
dp.include_router(approval_router)
dp.include_router(support_router)
dp.include_router(chat_router)
