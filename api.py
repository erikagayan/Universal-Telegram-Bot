from contextlib import asynccontextmanager

from aiogram.types import Update
from fastapi import FastAPI, HTTPException, Request, Response

from bot import bot, dp
from config import settings
from storage import redis as redis_store


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis_store.init(settings.redis_url)
    await bot.set_webhook(
        url=f"{settings.webhook_url.rstrip('/')}{settings.webhook_path}",
        secret_token=(
            settings.webhook_secret.get_secret_value()
            if settings.webhook_secret
            else None
        ),
        allowed_updates=dp.resolve_used_update_types(),
    )
    yield
    await bot.delete_webhook()
    await redis_store.close()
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
