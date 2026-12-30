from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base_model import BaseModel
from .progress_status_enum import ProgressStatus

if TYPE_CHECKING:
    from .category_model import Category
    from .user_model import User

class Task(BaseModel):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    
    title: Mapped[str]
    description: Mapped[str | None]

    status: Mapped[ProgressStatus] = mapped_column(default=ProgressStatus.PLANNING)

    is_deleted: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())
    completed_at: Mapped[datetime | None]

    owner: Mapped[User] = relationship(back_populates="tasks")
    categories: Mapped[list[Category]] = relationship(secondary="task_categories", back_populates="tasks")
