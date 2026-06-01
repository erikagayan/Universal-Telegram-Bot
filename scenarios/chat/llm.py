import aiohttp

from config import settings

_URL = "https://api.groq.com/openai/v1/chat/completions"


async def ask(messages: list[dict]) -> str:
    headers = {"Authorization": f"Bearer {settings.groq_api_key.get_secret_value()}"}
    # Request body - what exactly we send to the AI.
    payload = {"model": settings.groq_model, "messages": messages}
    async with aiohttp.ClientSession() as session:
        async with session.post(_URL, headers=headers, json=payload) as resp:
            resp.raise_for_status()
            data = await resp.json()
    return data["choices"][0]["message"]["content"]
