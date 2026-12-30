from typing import TYPE_CHECKING

from sqlalchemy import false
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base_model import BaseModel

if TYPE_CHECKING:
    from .task_model import Task

class User(BaseModel):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str]
    last_name: Mapped[str]

    is_deleted: Mapped[bool] = mapped_column(default=False, server_default=false())

    tasks: Mapped[list[Task]] = relationship(back_populates="owner")