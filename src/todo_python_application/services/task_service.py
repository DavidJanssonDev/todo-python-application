from collections.abc import Iterable

from ..database.database_code import DatabaseCore
from ..database.models import Category, ProgressStatus, Task
from ..database.repositories.database_repositories import Repositories
from .errors import NotFoundError, ValidationError
from .views import TaskView


class TaskService:
    """Everything a user can do with their own tasks."""

    def __init__(self, database: DatabaseCore) -> None:
        self._database = database

    def list_tasks(self, user_id: int) -> list[TaskView]:
        with self._database as repos:
            return [TaskView.from_model(task) for task in repos.tasks.list_for_owner(user_id)]

    def get_task(self, user_id: int, task_id: int) -> TaskView:
        with self._database as repos:
            return TaskView.from_model(self._owned_task(repos, user_id, task_id))

    def create_task(
        self,
        user_id: int,
        title: str,
        description: str = "",
        status: ProgressStatus = ProgressStatus.PLANNING,
        categories: Iterable[str] = (),
    ) -> TaskView:
        title = self._clean_title(title)
        with self._database as repos:
            if repos.users.get(user_id) is None:
                raise NotFoundError("That user no longer exists")
            task = repos.tasks.add(
                Task(
                    owner_id=user_id,
                    title=title,
                    description=description.strip() or None,
                    categories=self._find_or_create_categories(repos, categories),
                )
            )
            self._apply_status(repos, task, status)
            return TaskView.from_model(task)

    def update_task(
        self,
        user_id: int,
        task_id: int,
        title: str,
        description: str,
        status: ProgressStatus,
        categories: Iterable[str],
    ) -> TaskView:
        title = self._clean_title(title)
        with self._database as repos:
            task = self._owned_task(repos, user_id, task_id)
            task.title = title
            task.description = description.strip() or None
            task.categories = self._find_or_create_categories(repos, categories)
            self._apply_status(repos, task, status)
            repos.tasks.session.flush()
            return TaskView.from_model(task)

    def set_status(self, user_id: int, task_id: int, status: ProgressStatus) -> TaskView:
        with self._database as repos:
            task = self._owned_task(repos, user_id, task_id)
            self._apply_status(repos, task, status)
            return TaskView.from_model(task)

    def delete_task(self, user_id: int, task_id: int) -> None:
        with self._database as repos:
            repos.tasks.remove(self._owned_task(repos, user_id, task_id))

    @staticmethod
    def _clean_title(title: str) -> str:
        title = title.strip()
        if not title:
            raise ValidationError("A task needs a title")
        return title

    @staticmethod
    def _owned_task(repos: Repositories, user_id: int, task_id: int) -> Task:
        task = repos.tasks.get(task_id)
        if task is None or task.owner_id != user_id:
            raise NotFoundError("That task no longer exists")
        return task

    @staticmethod
    def _find_or_create_categories(repos: Repositories, names: Iterable[str]) -> list[Category]:
        # dict.fromkeys removes duplicates but keeps the order.
        unique_names = dict.fromkeys(name.strip() for name in names if name.strip())
        return [
            repos.categories.get_by_name(name) or repos.categories.add(Category(name=name))
            for name in unique_names
        ]

    @staticmethod
    def _apply_status(repos: Repositories, task: Task, status: ProgressStatus) -> None:
        if status is task.status:
            return  # Keeps the original completed_at when a finished task is edited.
        if status is ProgressStatus.COMPLETED:
            repos.tasks.complete(task)
        else:
            repos.tasks.reopen(task, status)
