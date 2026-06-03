# Universal Telegram Bot

![CI](https://github.com/erikagayan/Universal-Telegram-Bot/actions/workflows/ci.yml/badge.svg)

Telegram bot with AI chat, support tickets, leave approvals, persistent conversation history, and webhook delivery.

## Stack

| Layer | Tech |
|-------|------|
| Bot | aiogram 3 (FSM state in Redis) |
| HTTP / webhook | FastAPI + uvicorn |
| AI | OpenAI-compatible API (Groq, OpenRouter, OpenAI, …) |
| Chat memory | Redis (last 20 messages per user) |
| Support tickets | Redis (client → manager → client) |
| Leave approvals | Redis + inline buttons (employee → boss → employee) |
| Config | Pydantic Settings (`.env`) |

## Project layout

```
main.py              — entry point (uvicorn)
api.py               — FastAPI app, webhook endpoint, /health
bot.py               — Bot + Dispatcher + routers
config.py            — settings from .env
storage/redis.py     — shared Redis connection (data + FSM)
scenarios/welcome/   — /start
scenarios/chat/      — /aichat, AI handlers, llm, Redis history
scenarios/support/   — /support, tickets, manager replies
scenarios/approval/  — /vacation, Yes/No buttons, audit in Redis
```

## Bot commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message, exit AI chat |
| `/aichat` | Start AI chat |
| `/clear` | Clear chat history (in AI chat mode) |
| `/support` | Send a request to a manager |
| `/reply <id> <text>` | Manager: reply to support ticket (managers only) |
| `/vacation` | Request leave approval |

After `/aichat`, send any text — the bot replies via LLM and remembers context.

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

## Leave approval (`/vacation`)

Employee submits leave dates → boss gets a message with **Yes** / **No** buttons → decision is saved in Redis (who decided and when) → employee gets the result.

**Employee flow**

1. `/vacation`
2. Send dates in one message (e.g. `10–15 June`)
3. Wait for approval or rejection in the same chat

**Boss flow**

1. Add boss Telegram IDs to `.env` (`BOSS_IDS`)
2. When a new request arrives, the bot sends details with **Yes** / **No** buttons
3. Tap a button — no manual command needed

The boss message updates to show the decision:

```
Erik requests leave: 10–15 June

Request #1
Decision: Yes — Boss Name, 2026-06-01 12:30 UTC
```

Stored in Redis (`approval:1`):

- requester, dates, status (`approved` / `rejected`)
- `decided_by`, `decided_by_name`, `decided_at`

> Boss accounts must be listed in `BOSS_IDS`. For local testing you can use the same account as employee and boss (your ID in `BOSS_IDS`). Create a **new** request after each bot restart if buttons behave oddly.

## Tests & CI

GitHub Actions on every push/PR: **ruff** + **pytest**.

```bash
pip install ruff
ruff check .
pytest
```

Uses `fakeredis` — no real Redis or Telegram token required for unit tests.

## Prerequisites

- Python 3.11+
- Docker (Redis)
- LLM API key (e.g. [Groq](https://console.groq.com), [OpenRouter](https://openrouter.ai))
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
| `LLM_BASE_URL` | no | Default: `https://api.groq.com/openai/v1` |
| `LLM_API_KEY` | yes | API key for the LLM provider |
| `LLM_MODEL` | no | Default: `llama-3.1-8b-instant` |
| `MANAGER_IDS` | no | Comma-separated Telegram user IDs of support managers |
| `BOSS_IDS` | no | Comma-separated Telegram user IDs of leave approvers |
| `REDIS_URL` | no | Default: `redis://localhost:6379/0` |
| `WEBHOOK_URL` | yes | Public HTTPS base URL (no trailing slash) |
| `WEBHOOK_PATH` | no | Default: `/webhook` |
| `WEBHOOK_SECRET` | no | Secret token for webhook requests |
| `HOST` | no | Default: `0.0.0.0` |
| `PORT` | no | Default: `8000` |

**LLM examples** (change only `.env`, not code):

```env
# Groq
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=llama-3.1-8b-instant

# OpenRouter
LLM_BASE_URL=https://openrouter.ai/api/v1
LLM_MODEL=meta-llama/llama-3.3-70b-instruct:free
```
