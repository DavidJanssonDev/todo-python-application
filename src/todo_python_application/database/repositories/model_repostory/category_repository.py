from sqlalchemy import select
from sqlalchemy.orm import Session

from ..general_repository import Repository
from ...models import Category

class CategoryRepository(Repository[Category]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Category)

    def get_by_name(self, name: str) -> Category | None:
        return self.session.scalar(select(Category).where(Category.name  == name))