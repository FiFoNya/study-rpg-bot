import asyncio
import logging
from aiogram import Dispatcher, Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from handlers.user import user_router
from handlers.admin import admin_router
from database.engine import init_db, dell_db

from middlewares.database import DataBaseMiddleware
from config import config
import logging

logger = logging.getLogger(__name__)

async def main():
    bot = Bot(token=config.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN))
    logger.info("Бот запущен!")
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
