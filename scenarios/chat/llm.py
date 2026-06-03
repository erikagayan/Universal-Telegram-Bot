import aiohttp

from config import settings


def _chat_url() -> str:
    return f"{settings.llm_base_url.rstrip('/')}/chat/completions"


async def ask(messages: list[dict]) -> str:
    headers = {"Authorization": f"Bearer {settings.llm_api_key.get_secret_value()}"}
    payload = {"model": settings.llm_model, "messages": messages}
    async with aiohttp.ClientSession() as session:
        async with session.post(_chat_url(), headers=headers, json=payload) as resp:
            resp.raise_for_status()
            data = await resp.json()
    return data["choices"][0]["message"]["content"]
