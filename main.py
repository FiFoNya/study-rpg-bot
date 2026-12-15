import asyncio
import logging
from aiogram import Dispatcher, Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from handlers.user import user_router
from handlers.admin import admin_router
from database.engine import init_db, dell_db

from middlewares.database import DataBaseMiddleware

token = "9170325867:AAEVv0oW5149KsUFeDuGBug3wxn6l9iKN28"


async def main():
    bot = Bot(token=token, default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN))
    print("Бот запущен")
    await dell_db()
    await init_db()

    dp = Dispatcher()

    logging.basicConfig(level=logging.INFO)

    dp.include_router(user_router)
    dp.include_router(admin_router)

    dp.message.outer_middleware(DataBaseMiddleware())
    dp.callback_query.outer_middleware(DataBaseMiddleware())
    
    await dp.start_polling(bot, drop_pending_updates=True)


if __name__ == "__main__":
    asyncio.run(main())
