from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import BaseModel

class Repository[ModelT: BaseModel]:
    def __init__(self, session: Session, model: type[ModelT]) -> None:
        self.session = session
        self.model = model

    def add(self, item: ModelT) -> ModelT:
        self.session.add(item)
        self.session.flush()
        return item

    def get(self, item_id: int) -> ModelT | None:
        return self.session.get(self.model, item_id)

    def list_all(self) -> list[ModelT]:
        return list(self.session.scalars(select(self.model)))

    def remove(self, item: ModelT) -> None:
        self.session.delete(item)
        self.session.flush()