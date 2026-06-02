from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from config import settings
from scenarios.support import tickets
from scenarios.support.states import SupportStates
from scenarios.support.text import (
    MANAGER_ACCESS_DENIED_TEXT,
    MANAGER_NEW_TICKET_TEXT,
    MANAGER_REPLY_SENT_TEXT,
    MANAGER_REPLY_USAGE_TEXT,
    MANAGER_TICKET_NOT_FOUND_TEXT,
    SUPPORT_CREATED_TEXT,
    SUPPORT_REPLY_RECEIVED_TEXT,
    SUPPORT_START_TEXT,
)

router = Router(name="support")


def _is_manager(user_id: int) -> bool:
    return user_id in settings.manager_ids


@router.message(Command("support"))
async def cmd_support(message: Message, state: FSMContext) -> None:
    await state.set_state(SupportStates.describe)
    await message.answer(SUPPORT_START_TEXT)


@router.message(SupportStates.describe, F.text, ~F.text.startswith("/"))
async def on_ticket(message: Message, state: FSMContext) -> None:
    user = message.from_user
    ticket_id = await tickets.create(user.id, user.full_name, message.text)
    await state.clear()
    await message.answer(SUPPORT_CREATED_TEXT.format(id=ticket_id))

    manager_text = MANAGER_NEW_TICKET_TEXT.format(
        id=ticket_id,
        name=user.full_name,
        client_id=user.id,
        text=message.text,
    )
    for manager_id in settings.manager_ids:
        await message.bot.send_message(manager_id, manager_text)


@router.message(Command("reply"))
async def cmd_reply(message: Message, command: CommandObject) -> None:
    if not _is_manager(message.from_user.id):
        await message.answer(MANAGER_ACCESS_DENIED_TEXT)
        return

    args = (command.args or "").split(maxsplit=1)
    if len(args) < 2:
        await message.answer(MANAGER_REPLY_USAGE_TEXT)
        return

    try:
        ticket_id = int(args[0])
    except ValueError:
        await message.answer(MANAGER_REPLY_USAGE_TEXT)
        return

    ticket = await tickets.get(ticket_id)
    if not ticket or ticket["status"] != "open":
        await message.answer(MANAGER_TICKET_NOT_FOUND_TEXT.format(id=ticket_id))
        return

    reply_text = args[1]
    await message.bot.send_message(
        ticket["client_id"],
        SUPPORT_REPLY_RECEIVED_TEXT.format(id=ticket_id, text=reply_text),
    )
    await tickets.resolve(ticket_id)
    await message.answer(MANAGER_REPLY_SENT_TEXT.format(id=ticket_id))
