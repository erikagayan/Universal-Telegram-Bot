from contextlib import asynccontextmanager

from aiogram.types import Update
from fastapi import FastAPI, HTTPException, Request, Response

import bot
from config import settings
from storage import redis as redis_store


@asynccontextmanager
async def lifespan(app: FastAPI):
    bot.init_dispatcher(settings.redis_url)
    await bot.bot.set_webhook(
        url=f"{settings.webhook_url.rstrip('/')}{settings.webhook_path}",
        secret_token=(
            settings.webhook_secret.get_secret_value()
            if settings.webhook_secret
            else None
        ),
        allowed_updates=bot.dp.resolve_used_update_types(),
    )
    yield
    await bot.bot.delete_webhook()
    await redis_store.close()
    await bot.bot.session.close()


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

    update = Update.model_validate(await request.json(), context={"bot": bot.bot})
    await bot.dp.feed_update(bot.bot, update)
    return Response(status_code=200)
