from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from config import settings
from scenarios.approval import approvals
from scenarios.approval.states import ApprovalStates
from scenarios.approval.text import (
    ALREADY_DECIDED_TEXT,
    BOSS_ACCESS_DENIED_TEXT,
    BOSS_DECIDED_TEXT,
    BOSS_REQUEST_TEXT,
    DECISION_ERROR_TEXT,
    EMPLOYEE_APPROVED_TEXT,
    EMPLOYEE_REJECTED_TEXT,
    VACATION_ERROR_TEXT,
    VACATION_SENT_TEXT,
    VACATION_START_TEXT,
)

router = Router(name="approval")


def _is_boss(user_id: int) -> bool:
    return user_id in settings.boss_ids


def _parse_callback(data: str | None) -> tuple[int, str] | None:
    if not data:
        return None
    parts = data.split(":")
    if len(parts) != 3:
        return None
    try:
        if parts[0] == "ap":
            return int(parts[1]), parts[2]
        if parts[0] == "approval":
            return int(parts[2]), parts[1]
    except ValueError:
        return None
    return None


def _boss_keyboard(approval_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Yes",
                    callback_data=f"ap:{approval_id}:yes",
                ),
                InlineKeyboardButton(
                    text="No",
                    callback_data=f"ap:{approval_id}:no",
                ),
            ]
        ]
    )


@router.message(Command("vacation"))
async def cmd_vacation(message: Message, state: FSMContext) -> None:
    await state.set_state(ApprovalStates.dates)
    await message.answer(VACATION_START_TEXT)


@router.message(ApprovalStates.dates, F.text, ~F.text.startswith("/"))
async def on_vacation_request(message: Message, state: FSMContext) -> None:
    user = message.from_user
    try:
        approval_id = await approvals.create(user.id, user.full_name, message.text)
    except Exception:
        await message.answer(VACATION_ERROR_TEXT)
        return

    await state.clear()
    await message.answer(VACATION_SENT_TEXT.format(id=approval_id))

    boss_text = BOSS_REQUEST_TEXT.format(
        id=approval_id,
        name=user.full_name,
        text=message.text,
    )
    for boss_id in settings.boss_ids:
        await message.bot.send_message(
            boss_id,
            boss_text,
            reply_markup=_boss_keyboard(approval_id),
        )


@router.callback_query(F.data.startswith("ap:") | F.data.startswith("approval:"))
async def on_decision(callback: CallbackQuery) -> None:
    await callback.answer()

    parsed = _parse_callback(callback.data)
    if not parsed:
        return

    approval_id, action = parsed
    if action not in ("yes", "no"):
        return

    try:
        if not _is_boss(callback.from_user.id):
            await callback.message.answer(BOSS_ACCESS_DENIED_TEXT)
            return

        approval = await approvals.get(approval_id)
        if not approval or approval["status"] != "pending":
            await callback.message.answer(ALREADY_DECIDED_TEXT.format(id=approval_id))
            return

        approved = action == "yes"
        approval = await approvals.decide(
            approval_id,
            boss_id=callback.from_user.id,
            boss_name=callback.from_user.full_name,
            approved=approved,
        )
        if not approval:
            await callback.message.answer(ALREADY_DECIDED_TEXT.format(id=approval_id))
            return

        decision = "Yes" if approved else "No"
        if callback.message:
            decided_text = BOSS_DECIDED_TEXT.format(
                id=approval["id"],
                name=approval["requester_name"],
                text=approval["text"],
                decision=decision,
                boss_name=approval["decided_by_name"],
                decided_at=approval["decided_at"],
            )
            await callback.message.edit_text(decided_text, reply_markup=None)

        employee_text = (
            EMPLOYEE_APPROVED_TEXT if approved else EMPLOYEE_REJECTED_TEXT
        ).format(id=approval["id"], text=approval["text"])
        await callback.bot.send_message(approval["requester_id"], employee_text)
    except Exception:
        await callback.message.answer(DECISION_ERROR_TEXT)
