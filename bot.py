from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.redis import RedisStorage

from config import settings
from scenarios.approval import router as approval_router
from scenarios.chat import router as chat_router
from scenarios.support import router as support_router
from scenarios.welcome import router as welcome_router
from storage.redis import client
from storage.redis import init as init_redis

bot = Bot(token=settings.bot_token.get_secret_value())
dp: Dispatcher | None = None


def init_dispatcher(redis_url: str) -> Dispatcher:
    global dp
    init_redis(redis_url)
    dp = Dispatcher(storage=RedisStorage(redis=client()))
    dp.include_router(welcome_router)
    dp.include_router(approval_router)
    dp.include_router(support_router)
    dp.include_router(chat_router)
    return dp
