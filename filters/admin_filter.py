from aiogram.filters import BaseFilter
from aiogram.types import TelegramObject
from sqlalchemy.ext.asyncio import AsyncSession
from database.requests import get_user_data

class AdminFilter(BaseFilter):
    async def __call__(self, event: TelegramObject, session: AsyncSession) -> bool:
        user_tg = getattr(event, "from_user", None)
        if not user_tg:
            return False

        user = await get_user_data(tg_id = user_tg.id, session=session)
        if not user:
            return False
        return bool(user.is_admin)