from sqlalchemy import BigInteger, String, Integer, ForeignKey, Date
from sqlalchemy.orm import mapped_column, Mapped, DeclarativeBase, relationship
from sqlalchemy.ext.asyncio import AsyncAttrs

from datetime import date

class Base(AsyncAttrs, DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"

    id:Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tg_id:Mapped[int] = mapped_column(BigInteger, unique=True)
    username:Mapped[str | None] = mapped_column(String(100), nullable=True)
    level:Mapped[int] = mapped_column(Integer, default=1)
    xp:Mapped[int] = mapped_column(Integer, default=0)
    is_admin:Mapped[bool] = mapped_column(default=True)

    tasks:Mapped[list["Task"]] = relationship(back_populates="user", cascade="all, delete-orphan")

class Task(Base):
    __tablename__ = "tasks"

    id:Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    user_id:Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    title:Mapped[str] = mapped_column(String(255), nullable=False)
    xp_reward:Mapped[int] = mapped_column(default=10)
    is_completed:Mapped[bool] = mapped_column(default=False)
    deadline: Mapped[date | None] = mapped_column(Date, nullable=True)


    user:Mapped["User"] = relationship(back_populates="tasks")

