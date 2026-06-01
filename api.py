from contextlib import asynccontextmanager

from aiogram.types import Update
from fastapi import FastAPI, HTTPException, Request, Response

from bot import bot, dp
from config import settings
from scenarios.chat.history import close as close_history
from scenarios.chat.history import init as init_history


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_history(settings.redis_url)
    await bot.set_webhook(
        url=f"{settings.webhook_url.rstrip('/')}{settings.webhook_path}",
        secret_token=(
            settings.webhook_secret.get_secret_value()
            if settings.webhook_secret
            else None
        ),
    )
    yield
    await bot.delete_webhook()
    await close_history()
    await bot.session.close()


app = FastAPI(lifespan=lifespan)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post(settings.webhook_path)
async def telegram_webhook(request: Request) -> Response:
    if settings.webhook_secret:
        token = request.headers.get("X-Telegram-Bot-Api-Secret-Token")
        if token != settings.webhook_secret.get_secret_value():
            raise HTTPException(status_code=403)

    update = Update.model_validate(await request.json(), context={"bot": bot})
    await dp.feed_update(bot, update)
    return Response(status_code=200)
