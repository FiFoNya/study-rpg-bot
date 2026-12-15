from aiogram import Router
from aiogram.types import CallbackQuery, Message
from aiogram.filters import Command

from filters.admin_filter import AdminFilter

admin_router = Router()

admin_router.message.filter(AdminFilter())
admin_router.callback_query.filter(AdminFilter())

@admin_router.message(Command("admin"))
async def admin_menu(message: Message):
    await message.answer("Вы в админ меню!")