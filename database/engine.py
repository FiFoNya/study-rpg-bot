from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from database.models import Base
from config import config

import logging

logger = logging.getLogger(__name__)

engine = create_async_engine(url=config.database_url)

async_session = async_sessionmaker(engine, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        logger.info("БД была запущена!")
    

async def dell_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        logger.info("БД была удалена!")