from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..general_repository import Repository
from ...models import Task, ProgressStatus


class TaskRepository(Repository[Task]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Task)

    def get(self, item_id: int) -> Task | None:
        query = select(Task).where(Task.id == item_id, Task.is_deleted.is_(False))
        return self.session.scalar(query)

    def list_all(self) -> list[Task]:
        query = select(Task).where(Task.is_deleted.is_(False)).order_by(Task.created_at)
        return list(self.session.scalars(query))

    def list_for_owner(self, owner_id: int) -> list[Task]:
        query = (
            select(Task)
            .where(Task.owner_id == owner_id, Task.is_deleted.is_(False))
            .order_by(Task.created_at, Task.id)
        )
        return list(self.session.scalars(query))

    def remove(self, item: Task) -> None:
        item.is_deleted = True
        self.session.flush()

    def complete(self, task: Task) -> None:
        task.status = ProgressStatus.COMPLETED
        task.completed_at = datetime.now(UTC)
        self.session.flush()

    def reopen(self, task: Task, status: ProgressStatus) -> None:
        task.status = status
        task.completed_at = None
        self.session.flush()
