from ..database.database_code import DatabaseCore
from ..database.models import ProgressStatus
from .errors import NotFoundError, ServiceError, ValidationError
from .task_service import TaskService
from .user_service import UserService
from .views import TaskView, UserView


class Services:
    """The only entrance the user interface has to the stored data."""

    def __init__(self, database: DatabaseCore) -> None:
        self.users = UserService(database)
        self.tasks = TaskService(database)


__all__ = [
    "NotFoundError",
    "ProgressStatus",
    "ServiceError",
    "Services",
    "TaskService",
    "TaskView",
    "UserService",
    "UserView",
    "ValidationError",
]
