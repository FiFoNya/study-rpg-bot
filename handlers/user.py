from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram_calendar import SimpleCalendar, SimpleCalendarCallback

from sqlalchemy.ext.asyncio import AsyncSession


from database.requests import add_user_to_db, get_user_data, add_task_to_db, get_paginated_tasks, get_total_tasks_count, done_task, get_task, delete_task, update_xp, update_level
from keyboards.user_kb import get_main_menu_kb, get_return_menu_kb, get_task_menu_kb
from keyboards.callback_data import TaskCallback
from states.state import AddTaskState

import logging

logger = logging.getLogger(__name__)

user_router = Router()

@user_router.message(CommandStart())
async def start_bot(message: Message, session: AsyncSession):
    user_name = message.from_user.first_name

    tg_id = message.from_user.id
    username = message.from_user.username

    await add_user_to_db(session=session, tg_id=tg_id, username = username)


    await message.answer(
        f"Привет, {user_name}! Этот RPG бот, который будет тебе напоминать выполнять задания!", reply_markup=get_main_menu_kb()
    )

@user_router.callback_query(F.data == "profile")
async def show_profite(callback: CallbackQuery, session: AsyncSession):
    tg_id = callback.from_user.id

    await get_user_data(session=session, tg_id=tg_id)

    user = await get_user_data(tg_id=tg_id, session=session)

    text = (
        f"**👤Твой профиль👤**\n\n"
        f"🆔Телеграм айди: {tg_id}\n"
        f"🎖️Уровень: {user.level}\n"
        f"✨Опыт: {user.xp}/{user.level * 100}\n"
    )

    await callback.message.edit_text(text=text, reply_markup=get_return_menu_kb())
    await callback.answer()

@user_router.callback_query(F.data == "add_task")
async def start_add_task(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AddTaskState.waiting_for_title)

    await callback.message.edit_text("Введите название новой задачи:")
    await callback.answer()

@user_router.message(AddTaskState.waiting_for_title)
async def process_task_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text)

    await state.set_state(AddTaskState.waiting_for_date)
    await message.answer("Отлично! А теперь выберите дату, до каторой Вы выполните это задание:", reply_markup= await SimpleCalendar().start_calendar())

@user_router.callback_query(SimpleCalendarCallback.filter(), AddTaskState.waiting_for_date)
async def process_task_date(callback: CallbackQuery, callback_data: SimpleCalendarCallback, state: FSMContext,):
    selected, date = await SimpleCalendar().process_selection(callback, callback_data)
    if selected:
        task_deadline = date.date()
        await state.update_data(date=task_deadline)
        await state.set_state(AddTaskState.waiting_for_xp)
        await callback.message.edit_text("Хорошо! А теперь напишите число XP за задание(от 0 до 150):")

@user_router.message(AddTaskState.waiting_for_xp)
async def process_task_xp(message: Message, state: FSMContext, session: AsyncSession):
    xp = message.text
    tg_id = message.from_user.id
    if not xp.isdigit():
        await message.answer("Введите чисто! Попробуйте ещё раз:")
        return

    xp = int(xp)
    if xp > 150 or xp < 0:
        await message.answer("Введите число от 0 до 150:")
        return

    user = await get_user_data(tg_id=tg_id, session=session)
    data = await state.get_data()
    title = data["title"]
    deadline = data["date"]

    await state.clear()

    await add_task_to_db(title=title, user_id=user.id, xp_reward=xp, deadline=deadline,session=session)
    logger.info("Пользователь %s создал новую задачу", tg_id)
    await message.answer("Задача была создана!", reply_markup=get_main_menu_kb())

@user_router.callback_query(F.data == "return_to_main_menu")
async def show_main_menu(callback: CallbackQuery):
    user_name = callback.from_user.first_name

    await callback.message.edit_text(f"Вы вернулись в главное меню!", reply_markup=get_main_menu_kb())

@user_router.callback_query(F.data == "tasks")
async def show_task(callback: CallbackQuery, session: AsyncSession):
    page = 1
    tg_id = callback.from_user.id

    user = await get_user_data(session=session, tg_id = tg_id)

    task = await get_paginated_tasks(session=session, user_id=user.id, page = page)

    if not task:
        await callback.message.edit_text("У вас нет задач! Добавте новую задачу", reply_markup=get_return_menu_kb())
        return

    total_page = await get_total_tasks_count(session=session, user_id = user.id)
    task_status = "Статус: Выполнено!✅" if task.is_completed else "Статус: Выполняется!🚫"
    deadline = task.deadline.strftime('%d.%m.%Y') if task.deadline else "не назначен"
    await callback.message.edit_text(f"{task.title}\n\nНаграда: {task.xp_reward}\n{task_status}\nДедлайн: {deadline}", reply_markup=get_task_menu_kb(task_id=task.id, page=page, total_page=total_page))


@user_router.callback_query(TaskCallback.filter())
async def process_task_callback(callback: CallbackQuery, callback_data: TaskCallback, session: AsyncSession):
    action = callback_data.action
    page = callback_data.page
    task_id = callback_data.task_id

    user = await get_user_data(session = session, tg_id = callback.from_user.id)


    if action == "next" or action == "preview":
        task = await get_paginated_tasks(session = session, page = page, user_id = user.id)
        if not task:
            await callback.message.edit_text("У вас кончились задачи!", reply_markup=get_return_menu_kb())
            return
        
        total_page = await get_total_tasks_count(session=session, user_id = user.id)
        task_status = "Статус: Выполнено!✅" if task.is_completed else "Статус: Выполняется!🚫"
        deadline = task.deadline.strftime('%d.%m.%Y') if task.deadline else "не назначен"
        await callback.message.edit_text(f"{task.title}\n\nНаграда: {task.xp_reward} \n{task_status}\nДедлайн: {deadline}", reply_markup=get_task_menu_kb(task_id=task.id, page=page, total_page=total_page))
    
    elif action == "done":
        task = await get_task(session = session, task_id = task_id)
        if not task:
            await callback.message.edit_text("Это задание было удалено!", reply_markup=get_return_menu_kb())
            return

        if task.is_completed:
            await callback.answer("Задарние было выполнено ранее!")
            return

        await done_task(session=session, task_id=task_id)
        await callback.answer(f"Вам успешно было начислено {task.xp_reward} XP ✨")
        logger.info("Пользователь %s выполнил задачу %s", tg_id, task_id)
        new_xp = user.xp + task.xp_reward
        if new_xp >= (user.level * 100):
            new_xp = new_xp - user.level * 100
            new_level = user.level + 1
            await update_level(session=session, xp=new_xp, level = new_level, user_id = user.id)

        await update_xp(session=session, user_id = user.id, new_xp = new_xp)

        total_page = await get_total_tasks_count(session=session, user_id = user.id)

        task_status = "Статус: Выполнено!✅"
        deadline = task.deadline.strftime('%d.%m.%Y') if task.deadline else "не назначен"
        await callback.message.edit_text(f"{task.title}\n\nНаграда: {task.xp_reward}\n{task_status}\nДедлайн: {deadline}", reply_markup=get_task_menu_kb(task_id=task.id, page=page, total_page=total_page))

    elif action == "delete":
        task = await get_task(session = session, task_id = task_id)
        if not task:
            await callback.message.edit_text("Это задание было удалено!", reply_markup=get_return_menu_kb())
            return
        
        await delete_task(session = session, task_id = task_id)
        logger.info("Пользователь %s удалил задачу %s", tg_id, task_id)
        await callback.answer("Вы успешно удалили задание!")
        new_task = await get_paginated_tasks(session = session, page=1, user_id=user.id)
        if not new_task:
            await callback.message.edit_text("У вас нет больше заданий!", reply_markup=get_return_menu_kb())
            return
        total_page = await get_total_tasks_count(session=session, user_id = user.id)

        task_status = "Статус: Выполнено!✅" if new_task.is_completed else "Статус: Выполняется!🚫"
        deadline = new_task.deadline.strftime('%d.%m.%Y') if new_task.deadline else "не назначен"
        await callback.message.edit_text(f"{new_task.title}\n\nНаграда: {new_task.xp_reward}\n{task_status}\nДедлайн: {deadline}", reply_markup=get_task_menu_kb(task_id=new_task.id, page=page, total_page=total_page))
