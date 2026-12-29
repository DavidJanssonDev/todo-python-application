from sqlalchemy import select
from sqlalchemy.orm import Session

from ..general_repository import Repository
from ...models import User

class UserRepository(Repository[User]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, User)

    def get(self, item_id: int) -> User | None:
        query = select(User).where(User.id == item_id, User.is_deleted.is_(False))
        return self.session.scalar(query)

    def list_all(self) -> list[User]:
        query = select(User).where(User.is_deleted.is_(False))
        return list(self.session.scalars(query))

    def remove(self, item: User) -> None:
        item.is_deleted = True
        for task in item.tasks:
            task.is_deleted = True
        self.session.flush()