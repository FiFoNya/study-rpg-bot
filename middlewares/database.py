from typing import Callable, Awaitable, Any, Dict
from aiogram.types import TelegramObject
from aiogram import BaseMiddleware
from sqlalchemy.ext.asyncio import AsyncSession

from database.engine import async_session

class DataBaseMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any], Awaitable[Any]], Any],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        async with async_session() as session:
            data['session'] = session

            return await handler(event, data)