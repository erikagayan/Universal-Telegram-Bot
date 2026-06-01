import aiohttp

from config import settings

_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-2.5-flash:generateContent"
)
_session: aiohttp.ClientSession | None = None


def _get_session() -> aiohttp.ClientSession:
    global _session
    if _session is None or _session.closed:
        _session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=60))
    return _session


async def close() -> None:
    global _session
    if _session and not _session.closed:
        await _session.close()
        _session = None


async def ask(user_text: str) -> str:
    async with _get_session().post(
        _URL,
        params={"key": settings.gemini_api_key.get_secret_value()},
        json={"contents": [{"parts": [{"text": user_text}]}]},
    ) as resp:
        resp.raise_for_status()
        data = await resp.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]
