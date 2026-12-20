from aiogram.filters import BaseFilter
from aiogram.types import TelegramObject
from sqlalchemy.ext.asyncio import AsyncSession
from database.requests import get_user_data
from config import config 

import logging

logger = logging.getLogger(__name__)

class AdminFilter(BaseFilter):
    async def __call__(self, event: TelegramObject, session: AsyncSession) -> bool:
        return bool(event.from_user and event.from_user.id in config.admin_ids)