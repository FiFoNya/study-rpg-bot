from database.engine import async_session
from database.models import User, Task
from sqlalchemy import select, func, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

async def add_user_to_db(session: AsyncSession, tg_id:int, username: str | None):
        result = await session.execute(select(User).where(User.tg_id == tg_id))
        user = result.scalar_one_or_none()

        if not user:
            new_user = User(tg_id = tg_id, username = username)
            session.add(new_user)
            await session.commit()

async def get_user_data(session: AsyncSession, tg_id:int):
        query = select(User).where(User.tg_id == tg_id)
        result = await session.execute(query)
        return result.scalar_one_or_none()

async def add_task_to_db(session: AsyncSession, title: str, xp_reward: int, user_id: int, deadline):
        new_task = Task(title=title, xp_reward=xp_reward, user_id=user_id, deadline=deadline)

        session.add(new_task)
        await session.commit()

async def done_task(session: AsyncSession, task_id: int):
        query = update(Task).where(Task.id == task_id).values(is_completed=True)
        await session.execute(query)
        await session.commit()

async def delete_task(session: AsyncSession, task_id: int):
        query =  delete(Task).where(Task.id == task_id)
        await session.execute(query)
        await session.commit()

async def get_task(session: AsyncSession, task_id: int):
        query = select(Task).where(Task.id == task_id)
        result = await session.execute(query)
        return result.scalar_one_or_none()

async def update_xp(session: AsyncSession, user_id: int, new_xp: int):
        query = update(User).where(User.id == user_id).values(xp = new_xp)
        await session.execute(query)
        await session.commit()

async def update_level(session: AsyncSession, level: int, xp: int,user_id: int):
        query = update(User).where(User.id == user_id).values(xp=xp, level=level)
        await session.execute(query)
        await session.commit()

async def get_paginated_tasks(session: AsyncSession, page: int, user_id: int):
        offset = page - 1
        query = select(Task).where(Task.user_id==user_id).limit(1).offset(offset)
        result = await session.execute(query)
        return result.scalar_one_or_none()

async def get_total_tasks_count(session: AsyncSession, user_id: int):
        result = await session.execute(
                select(func.count(Task.id)).where(Task.user_id == user_id)
        )

        return result.scalar()