from datetime import date, datetime

from sqlalchemy import ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from utils import days_left
from .base import Base


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("todo_practice.users.id", ondelete="CASCADE"), index=True
    )
    owner = relationship("User", back_populates="tasks")
    title: Mapped[str] = mapped_column(String(256))
    description: Mapped[str | None] = mapped_column(Text)
    is_important: Mapped[bool] = mapped_column(default=False)
    is_urgent: Mapped[bool] = mapped_column(default=False)
    quadrant: Mapped[str] = mapped_column(String(2))
    completed: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    completed_at: Mapped[datetime | None]
    deadline_at: Mapped[date | None]

    @property
    def days_until_deadline(self):
        return days_left(self.deadline_at)

    @property
    def status_message(self):
        if self.completed:
            return "Выполнена"
        days = self.days_until_deadline
        if days is None:
            return "Без срока"
        if days < 0:
            return f"Просрочена на {abs(days)} дн."
        return "Срок сегодня" if days == 0 else f"Осталось дней: {days}"
