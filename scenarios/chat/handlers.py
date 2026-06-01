from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from scenarios.chat.llm import ask
from scenarios.chat.states import ChatStates
from scenarios.chat.text import AICHAT_ERROR_TEXT, AICHAT_START_TEXT

router = Router(name="chat")


@router.message(Command("aichat"))
async def cmd_aichat(message: Message, state: FSMContext) -> None:
    await state.set_state(ChatStates.active)
    await message.answer(AICHAT_START_TEXT)


@router.message(ChatStates.active, F.text, ~F.text.startswith("/"))
async def on_text(message: Message) -> None:
    await message.bot.send_chat_action(message.chat.id, "typing")
    try:
        reply = await ask(message.text)
    except Exception:
        await message.answer(AICHAT_ERROR_TEXT)
        return
    await message.answer(reply)
