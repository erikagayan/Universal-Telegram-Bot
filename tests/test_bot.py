import pytest

from scenarios.approval import approvals
from scenarios.approval.handlers import _parse_callback
from scenarios.chat import history
from scenarios.support import tickets


@pytest.mark.parametrize(
    "data,expected",
    [
        ("ap:3:yes", (3, "yes")),
        ("approval:no:2", (2, "no")),
        ("bad", None),
    ],
)
def test_parse_approval_callback(data, expected):
    assert _parse_callback(data) == expected


@pytest.mark.asyncio
async def test_chat_history_roundtrip(redis):
    user_id = 42
    messages = [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": "hello"},
    ]
    await history.save_history(user_id, messages)
    assert await history.get_history(user_id) == messages


@pytest.mark.asyncio
async def test_support_ticket_resolve(redis):
    ticket_id = await tickets.create(1, "Ivan", "Payment issue")
    ticket = await tickets.get(ticket_id)
    assert ticket["status"] == "open"
    await tickets.resolve(ticket_id)
    assert (await tickets.get(ticket_id))["status"] == "closed"


@pytest.mark.asyncio
async def test_approval_decide(redis):
    approval_id = await approvals.create(10, "Ivan", "6-8 June")
    result = await approvals.decide(
        approval_id,
        boss_id=99,
        boss_name="Boss",
        approved=True,
    )
    assert result["status"] == "approved"
    assert result["decided_by"] == 99
    assert result["decided_by_name"] == "Boss"
    assert result["decided_at"] is not None


@pytest.mark.asyncio
async def test_history_trims_to_max_messages(redis):
    user_id = 7
    long_history = [{"role": "user", "content": f"msg {i}"} for i in range(25)]
    await history.save_history(user_id, long_history)
    assert len(await history.get_history(user_id)) == history.MAX_MESSAGES
