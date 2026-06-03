from aiogram.fsm.state import State, StatesGroup


class ApprovalStates(StatesGroup):
    dates = State()
