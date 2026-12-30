from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Self

from ..database.models import ProgressStatus, Task, User


def _as_utc(value: datetime) -> datetime:
    # SQLite stores the times as UTC but drops the time zone.
    return value.replace(tzinfo=UTC)


@dataclass(frozen=True)
class UserView:
    id: int
    first_name: str
    last_name: str

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    @classmethod
    def from_model(cls, user: User) -> Self:
        return cls(user.id, user.first_name, user.last_name)


@dataclass(frozen=True)
class TaskView:
    id: int
    title: str
    description: str | None
    status: ProgressStatus
    categories: tuple[str, ...]
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None

    @classmethod
    def from_model(cls, task: Task) -> Self:
        return cls(
            id=task.id,
            title=task.title,
            description=task.description,
            status=task.status,
            categories=tuple(sorted(category.name for category in task.categories)),
            created_at=_as_utc(task.created_at),
            updated_at=_as_utc(task.updated_at),
            completed_at=_as_utc(task.completed_at) if task.completed_at else None,
        )
