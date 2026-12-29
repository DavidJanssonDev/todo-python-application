from sqlalchemy.orm import Session

from .model_repostory.user_repository import UserRepository
from .model_repostory.category_repository import CategoryRepository
from .model_repostory.task_repository import TaskRepository

class Repositories:
    def __init__(self, session: Session) -> None:
        self.users = UserRepository(session)
        self.categories = CategoryRepository(session)
        self.tasks = TaskRepository(session)