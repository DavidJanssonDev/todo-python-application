from datetime import datetime

from rich.console import Group, RenderableType
from rich.table import Table
from rich.text import Text

from ...services import ProgressStatus, Services, TaskView, UserView
from .. import keys
from ..theme import heading, status_text
from .base import Pop, Push, Result, Screen
from .form import TaskForm
from .help import HelpScreen

KEYS = [
    ("e", "Edit the task"),
    ("c", "Complete or reopen the task"),
    ("Esc", "Back to the list"),
]


def toggle_completed(services: Services, user: UserView, task: TaskView) -> TaskView:
    completed = task.status is ProgressStatus.COMPLETED
    status = ProgressStatus.PLANNING if completed else ProgressStatus.COMPLETED
    return services.tasks.set_status(user.id, task.id, status)


def _local_time(value: datetime) -> str:
    return f"{value.astimezone():%Y-%m-%d %H:%M}"


class TaskDetailsScreen(Screen):
    def __init__(self, services: Services, user: UserView, task: TaskView) -> None:
        self._services = services
        self._user = user
        self._task = task

    def refresh(self) -> None:
        self._task = self._services.tasks.get_task(self._user.id, self._task.id)

    def render(self, height: int) -> RenderableType:
        task = self._task
        table = Table(box=None, show_header=False, padding=(0, 2, 0, 0))
        table.add_column(style="label", no_wrap=True)
        table.add_column(overflow="fold")
        table.add_row("Title", Text(task.title, style="bold"))
        table.add_row("Status", status_text(task.status))
        table.add_row("Categories", Text(", ".join(task.categories)))
        table.add_row("Created", _local_time(task.created_at))
        table.add_row("Updated", _local_time(task.updated_at))
        if task.completed_at is not None:
            table.add_row("Completed", _local_time(task.completed_at))
        table.add_row("Description", Text(task.description or ""))
        return Group(heading(self._user.full_name), table)

    def handle(self, pressed: str) -> Result:
        match pressed.lower():
            case keys.ESCAPE:
                return Pop()
            case "e":
                return Push(TaskForm(self._services, self._user, self._task))
            case "c":
                self._task = toggle_completed(self._services, self._user, self._task)
            case "?":
                return Push(HelpScreen(KEYS))
            case _:
                pass
        return None
