# Universal Telegram Bot

![CI](https://github.com/erikagayan/Universal-Telegram-Bot/actions/workflows/ci.yml/badge.svg)

Telegram bot with AI chat, support tickets, leave approvals, persistent conversation history, and webhook delivery. Containerized with Docker Compose (bot + Redis).

## Features

| Feature | Description |
|---------|-------------|
| **AI chat** | `/aichat` — OpenAI-compatible LLM (Groq, OpenRouter, OpenAI, …); context stored in Redis |
| **Chat memory** | Last **20** messages per user (`/clear` resets); key `chat:history:{user_id}` |
| **Support** | `/support` — client ticket; managers use `/reply <id> <text>` (`MANAGER_IDS`) |
| **Leave approval** | `/vacation` — boss gets **Yes** / **No** inline buttons; audit in Redis (`BOSS_IDS`) |
| **Webhook** | FastAPI + uvicorn (no long polling); `WEBHOOK_URL` + optional `WEBHOOK_SECRET` |
| **Redis** | One shared client for data, FSM (`RedisStorage`), and chat history |
| **Docker Compose** | `redis` + `bot` services, `.env` via `env_file`, reproducible local/prod stack |
| **CI** | GitHub Actions: **ruff** lint + **pytest** (fakeredis, no live Telegram/LLM) |

## Stack

| Layer | Tech |
|-------|------|
| Bot | aiogram 3, routers per scenario |
| FSM | `RedisStorage` on shared Redis client |
| HTTP | FastAPI + uvicorn (`main.py` → `api:app`) |
| Delivery | Telegram webhook (`POST` on `WEBHOOK_PATH`) |
| AI | OpenAI-compatible `POST …/chat/completions` (`LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`) |
| Persistence | Redis 7/8 — chat history, tickets, approvals, FSM |
| Config | Pydantic Settings (`.env`) |
| Containers | `Dockerfile`, `docker-compose.yml` |
| Quality | ruff (`pyproject.toml`), pytest + fakeredis |

## Architecture

```
Telegram → HTTPS (ngrok / prod) → FastAPI webhook → Dispatcher → scenario routers
                                        ↓
                              Redis (history, tickets, approvals, FSM)
                                        ↓
                              LLM API (OpenAI-compatible)
```

- **`main.py`** — only starts uvicorn; no bot logic here.
- **`api.py`** — lifespan: init Redis + dispatcher, register webhook, `/health`, webhook handler.
- **`bot.py`** — `init_dispatcher(redis_url)`: single `storage/redis.py` client + `RedisStorage`.
- **Scenarios** — `scenarios/<name>/` (handlers, text, domain modules like `history.py`, `tickets.py`, `approvals.py`).

On startup the bot calls `set_webhook` with `allowed_updates=dp.resolve_used_update_types()` (includes callback queries for approval buttons).

## Project layout

```
.github/workflows/ci.yml   — ruff + pytest on push/PR
Dockerfile                 — bot image (Python 3.12-slim)
docker-compose.yml         — redis + bot
.dockerignore
.env.example
main.py                    — uvicorn entry
api.py                     — FastAPI, webhook, /health
bot.py                     — Bot, Dispatcher, router wiring
config.py                  — settings from .env
storage/redis.py           — shared async Redis (init / client / close)
scenarios/welcome/         — /start
scenarios/chat/            — /aichat, /clear, llm.py, history.py
scenarios/support/         — /support, /reply, tickets.py
scenarios/approval/        — /vacation, inline Yes/No, approvals.py
tests/test_bot.py          — unit tests (fakeredis)
tests/conftest.py          — fake env + redis fixture
pytest.ini                 — asyncio_mode, pythonpath
pyproject.toml             — ruff config
requirements.txt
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

After `/aichat`, send any text — the bot replies via LLM and remembers context (up to 20 messages).

## AI chat

- Provider is configured only via `.env` (`LLM_*`), not hardcoded to one vendor.
- Requests go to `{LLM_BASE_URL}/chat/completions` with OpenAI-style `messages`.
- History is stored in Redis as JSON; older messages are trimmed on save (`MAX_MESSAGES = 20`).

Switch provider by editing `.env` (see [LLM examples](#llm-provider-examples) below).

## Support tickets

Client describes a problem → managers get notified → manager replies from the same bot → client sees the answer.

**Client flow**

1. `/support`
2. Send one message with the problem
3. Wait for a manager reply in the same chat

**Manager flow**

1. Add manager Telegram IDs to `.env` (`MANAGER_IDS`)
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

Callback data format: `ap:{id}:yes` or `ap:{id}:no` (legacy `approval:yes:{id}` also parsed).

The boss message updates to show the decision:

```
Erik requests leave: 10–15 June

Request #1
Decision: Yes — Boss Name, 2026-06-01 12:30 UTC
```

Stored in Redis (e.g. `approval:1`):

- requester, dates, status (`approved` / `rejected`)
- `decided_by`, `decided_by_name`, `decided_at`

> Boss accounts must be listed in `BOSS_IDS`. For local testing you can use the same account as employee and boss. Create a **new** request after each bot restart if buttons behave oddly.

## Webhook (local & Docker)

Telegram requires a public **HTTPS** URL. Locally use [ngrok](https://ngrok.com) (or similar) pointing at port **8000**.

1. Start the bot (see [Docker Compose](#docker-compose-bot--redis) or [Run without Compose](#run-without-compose)).
2. Tunnel: `ngrok http 8000`
3. Set in `.env` (base URL only, **no** trailing slash, **no** path in `WEBHOOK_URL`):

```env
WEBHOOK_URL=https://your-subdomain.ngrok-free.dev
WEBHOOK_PATH=/webhook
WEBHOOK_SECRET=optional-random-string
```

4. Restart the bot / `docker compose up --build` — webhook is registered on startup.

Check: `http://localhost:8000/health` → `{"status":"ok"}`

> Free ngrok URL changes on restart — update `WEBHOOK_URL` and restart the bot.

If `WEBHOOK_SECRET` is set, Telegram must send matching `X-Telegram-Bot-Api-Secret-Token`.

## Prerequisites

- Python 3.11+ (optional if you use Docker Compose only)
- Docker & Docker Compose
- LLM API key (e.g. [Groq](https://console.groq.com), [OpenRouter](https://openrouter.ai))
- [ngrok](https://ngrok.com) for local webhook (production: real HTTPS domain)

## Setup (local Python)

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# fill in .env
```

## Docker Compose (bot + Redis)

Containerized stack — reproducible local/prod setup:

```bash
cp .env.example .env
# fill in BOT_TOKEN, LLM_API_KEY, WEBHOOK_URL, MANAGER_IDS, BOSS_IDS, …
docker compose up --build
```

| Service | Role |
|---------|------|
| `redis` | Redis 7 Alpine, port `6379`, healthcheck |
| `bot` | Built from `Dockerfile`; `env_file: .env`; waits for healthy Redis |

Compose sets `REDIS_URL=redis://redis:6379/0` (overrides localhost in `.env` inside the bot container).

- Bot API: `http://localhost:8000` (host port from `PORT` in `.env`, default `8000`)
- Health: `http://localhost:8000/health`
- Webhook: run `ngrok http 8000` on the host, update `WEBHOOK_URL`, rebuild/restart compose

```bash
docker compose down          # stop
docker compose up --build -d # detached (optional)
```

`.dockerignore` keeps `.env`, `.venv`, tests, and cache out of the image build context (runtime still loads `.env` via Compose `env_file`).

## Run without Compose

**Terminal 1** — Redis:

```bash
docker run -d --name my-redis -p 6379:6379 redis
```

Ensure `.env` has `REDIS_URL=redis://localhost:6379/0`.

**Terminal 2** — bot:

```bash
python main.py
```

**Terminal 3** — tunnel (see [Webhook](#webhook-local--docker)).

## Tests & CI

GitHub Actions (`.github/workflows/ci.yml`) on every push/PR:

1. Python 3.13
2. `ruff check .`
3. `pytest`

Local:

```bash
pip install -r requirements.txt ruff
ruff check .
pytest
```

Uses **fakeredis** and fake env in `tests/conftest.py` — no real Redis, Telegram, or LLM calls.

| Test | What it checks |
|------|----------------|
| `test_parse_approval_callback` (×3) | Callback data `ap:3:yes`, legacy `approval:no:2`, invalid `bad` |
| `test_chat_history_roundtrip` | Save and load chat history in Redis |
| `test_support_ticket_resolve` | Ticket `open` → `closed` after resolve |
| `test_approval_decide` | Approve request; `decided_by`, `decided_at` set |
| `test_history_trims_to_max_messages` | 25 messages saved → 20 kept |

**7** test runs total (**5** test functions).

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `BOT_TOKEN` | yes | Telegram bot token from @BotFather |
| `LLM_BASE_URL` | no | Default: `https://api.groq.com/openai/v1` |
| `LLM_API_KEY` | yes | API key for the LLM provider |
| `LLM_MODEL` | no | Default: `llama-3.1-8b-instant` |
| `MANAGER_IDS` | no | Comma-separated Telegram user IDs of support managers |
| `BOSS_IDS` | no | Comma-separated Telegram user IDs of leave approvers |
| `REDIS_URL` | no | Default: `redis://localhost:6379/0`; Compose uses `redis://redis:6379/0` |
| `WEBHOOK_URL` | yes | Public HTTPS **base** URL (no trailing slash) |
| `WEBHOOK_PATH` | no | Default: `/webhook` |
| `WEBHOOK_SECRET` | no | Secret token for webhook requests |
| `HOST` | no | Default: `0.0.0.0` |
| `PORT` | no | Default: `8000` |

### LLM provider examples

Change only `.env`, not code:

```env
# Groq
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=llama-3.1-8b-instant

# OpenRouter
LLM_BASE_URL=https://openrouter.ai/api/v1
LLM_MODEL=meta-llama/llama-3.3-70b-instruct:free
```

> Use `LLM_*` variables. Older `GROQ_*` names are not read by `config.py`.
