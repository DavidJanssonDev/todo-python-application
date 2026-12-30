

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from .base_model import BaseModel


class TaskCategory(BaseModel):
    __tablename__ = "task_categories"

    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id"), primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), primary_key=True)
