# Universal Telegram Bot

Telegram bot with AI chat, client support tickets, persistent conversation history, and webhook delivery.

## Stack

| Layer | Tech |
|-------|------|
| Bot | aiogram 3 |
| HTTP / webhook | FastAPI + uvicorn |
| AI | Groq (OpenAI-compatible API) |
| Chat memory | Redis (last 20 messages per user) |
| Support tickets | Redis (client → manager → client) |
| Config | Pydantic Settings (`.env`) |

## Project layout

```
main.py              — entry point (uvicorn)
api.py               — FastAPI app, webhook endpoint, /health
bot.py               — Bot + Dispatcher + routers
config.py            — settings from .env
scenarios/welcome/   — /start
scenarios/chat/      — /aichat, AI handlers, llm, Redis history
scenarios/support/   — /support, tickets, manager replies
```

## Bot commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message, exit AI chat |
| `/aichat` | Start AI chat |
| `/clear` | Clear chat history (in AI chat mode) |
| `/support` | Send a request to a manager |
| `/reply <id> <text>` | Manager: reply to request (managers only) |

After `/aichat`, send any text — the bot replies via Groq and remembers context.

## Support tickets

Client describes a problem → managers get notified → manager replies from the same bot → client sees the answer.

**Client flow**

1. `/support`
2. Send one message with the problem
3. Wait for a manager reply in the same chat

**Manager flow**

1. Add manager Telegram IDs to `.env` (see `MANAGER_IDS` below)
2. When a new request arrives, the bot sends ticket details
3. Reply with: `/reply 1 your message` (replace `1` with the request ID)

Example:

```
/reply 1 We will contact you within an hour
```

The client receives:

```
Manager reply (request #1):

We will contact you within an hour
```

> Manager accounts must be listed in `MANAGER_IDS`. Get a Telegram ID via [@userinfobot](https://t.me/userinfobot).

## Prerequisites

- Python 3.11+
- Docker (Redis)
- [Groq API key](https://console.groq.com)
- [ngrok](https://ngrok.com) (local dev — Telegram needs a public HTTPS URL)

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# fill in .env
```

Start Redis:

```bash
docker run -d --name my-redis -p 6379:6379 redis
```

## Run (webhook)

**Terminal 1** — bot:

```bash
python main.py
```

**Terminal 2** — public tunnel:

```bash
ngrok http 8000
```

Copy the `https://....ngrok-free.dev` URL into `.env`:

```env
WEBHOOK_URL=https://your-subdomain.ngrok-free.dev
WEBHOOK_PATH=/webhook
```

Restart `python main.py`. On startup the bot registers the webhook with Telegram.

Check: `http://localhost:8000/health` → `{"status":"ok"}`

> Free ngrok URL changes on restart — update `WEBHOOK_URL` and restart the bot.

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `BOT_TOKEN` | yes | Telegram bot token from @BotFather |
| `GROQ_API_KEY` | yes | Groq API key |
| `GROQ_MODEL` | no | Default: `llama-3.1-8b-instant` |
| `MANAGER_IDS` | no | Comma-separated Telegram user IDs of managers |
| `REDIS_URL` | no | Default: `redis://localhost:6379/0` |
| `WEBHOOK_URL` | yes | Public HTTPS base URL (no trailing slash) |
| `WEBHOOK_PATH` | no | Default: `/webhook` |
| `WEBHOOK_SECRET` | no | Secret token for webhook requests |
| `HOST` | no | Default: `0.0.0.0` |
| `PORT` | no | Default: `8000` |
