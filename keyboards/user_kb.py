from aiogram.types import InlineKeyboardButton, KeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from keyboards.callback_data import TaskCallback

def get_main_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.button(text="👤Профиль", callback_data="profile")
    builder.button(text="📋Мои задачи", callback_data="tasks")
    builder.button(text="➕Добавить задачу", callback_data="add_task")

    builder.adjust(2,1)
    return builder.as_markup()

def get_return_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.button(text="↩️", callback_data="return_to_main_menu")

    builder.adjust(1)
    return builder.as_markup()

def get_task_menu_kb(task_id: int, total_page: int, page: int = 1) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.button(text="Выполнил✅", callback_data=TaskCallback(action="done", task_id=task_id, page = page))
    builder.button(text="Удалить❌", callback_data=TaskCallback(action="delete", task_id=task_id, page = page))

    if page > 1:
        builder.button(text="⬅️", callback_data=TaskCallback(action="preview", task_id=task_id, page = page - 1))

    builder.button(text=f"{page}/{total_page}", callback_data="ignore")

    if total_page > page:
        builder.button(text="➡️", callback_data=TaskCallback(action="next", task_id=task_id, page = page + 1))
    
    builder.button(text="↩️", callback_data="return_to_main_menu")

    builder.adjust(2, 3, 1)

    return builder.as_markup()