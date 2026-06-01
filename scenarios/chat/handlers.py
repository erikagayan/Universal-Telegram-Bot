from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from scenarios.chat.history import clear_history, get_history, save_history
from scenarios.chat.llm import ask
from scenarios.chat.states import ChatStates
from scenarios.chat.text import (
    AICHAT_CLEAR_TEXT,
    AICHAT_ERROR_TEXT,
    AICHAT_START_TEXT,
)

router = Router(name="chat")


@router.message(Command("aichat"))
async def cmd_aichat(message: Message, state: FSMContext) -> None:
    await state.set_state(ChatStates.active)
    await message.answer(AICHAT_START_TEXT)


# Clear command
@router.message(ChatStates.active, Command("clear"))
async def cmd_clear(message: Message) -> None:
    await clear_history(message.from_user.id)
    await message.answer(AICHAT_CLEAR_TEXT)


# AI method
@router.message(ChatStates.active, F.text, ~F.text.startswith("/"))
async def on_text(message: Message) -> None:
    user_id = message.from_user.id
    user_msg = {"role": "user", "content": message.text}

    await message.bot.send_chat_action(message.chat.id, "typing")
    try:
        history = await get_history(user_id)
        reply = await ask(history + [user_msg])
        history.append(user_msg)
        history.append({"role": "assistant", "content": reply})
        await save_history(user_id, history)
    except Exception:
        await message.answer(AICHAT_ERROR_TEXT)
        return

    await message.answer(reply)
