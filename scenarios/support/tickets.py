import json

from storage.redis import client

_COUNTER = "ticket:counter"


async def create(client_id: int, client_name: str, text: str) -> int:
    ticket_id = await client().incr(_COUNTER)
    ticket = {
        "id": ticket_id,
        "client_id": client_id,
        "client_name": client_name,
        "text": text,
        "status": "open",
    }
    await client().set(f"ticket:{ticket_id}", json.dumps(ticket))
    return ticket_id


async def get(ticket_id: int) -> dict | None:
    raw = await client().get(f"ticket:{ticket_id}")
    return json.loads(raw) if raw else None


async def resolve(ticket_id: int) -> None:
    ticket = await get(ticket_id)
    if ticket:
        ticket["status"] = "closed"
        await client().set(f"ticket:{ticket_id}", json.dumps(ticket))
