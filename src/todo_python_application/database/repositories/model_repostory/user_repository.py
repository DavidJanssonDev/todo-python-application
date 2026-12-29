from sqlalchemy.orm import Session

from ..general_repository import Repository
from ...models import User

class UserRepository(Repository[User]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, User)