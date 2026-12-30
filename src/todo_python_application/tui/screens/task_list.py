from rich.console import Group, RenderableType
from rich.table import Table
from rich.text import Text

from ...services import Services, TaskView, UserView
from .. import keys
from ..selection import Selection
from ..theme import STATUS_LABELS, heading, status_text
from .base import Pop, Push, Quit, Result, Screen
from .confirm import ConfirmScreen
from .form import TaskForm
from .help import HelpScreen
from .task_details import TaskDetailsScreen, toggle_completed

KEYS = [
    ("Up/Down", "Move"),
    ("Enter", "Open the task"),
    ("a", "Add a task"),
    ("e", "Edit the task"),
    ("c", "Complete or reopen the task"),
    ("d", "Delete the task"),
    ("u, Esc", "Switch user"),
    ("q", "Quit"),
]

LINES_ABOVE_ROWS = 3  # The heading, an empty line and the column names.


class TaskListScreen(Screen):
    """The main screen: every task of the chosen user."""

    def __init__(self, services: Services, user: UserView) -> None:
        self._services = services
        self._user = user
        self._tasks: list[TaskView] = []
        self._selection = Selection()

    def refresh(self) -> None:
        self._tasks = self._services.tasks.list_tasks(self._user.id)
        self._selection.clamp(len(self._tasks))

    def render(self, height: int) -> RenderableType:
        title = heading(self._user.full_name)
        if not self._tasks:
            return Group(title, Text("  No tasks yet. Press a to add one.", style="muted"))

        table = Table(box=None, expand=True, padding=(0, 2, 0, 0), header_style="muted")
        table.add_column("", width=1)
        table.add_column("Title", ratio=3, no_wrap=True, overflow="ellipsis")
        table.add_column("Status", width=11, no_wrap=True)
        table.add_column("Category", ratio=2, no_wrap=True, overflow="ellipsis")
        for index in self._selection.visible(len(self._tasks), height - LINES_ABOVE_ROWS):
            task = self._tasks[index]
            selected = index == self._selection.index
            table.add_row(
                ">" if selected else "",
                Text(task.title),
                Text(STATUS_LABELS[task.status]) if selected else status_text(task.status),
                Text(", ".join(task.categories)),
                style="selected" if selected else None,
            )
        return Group(title, table)

    def handle(self, pressed: str) -> Result:
        match pressed.lower():
            case "a":
                return Push(TaskForm(self._services, self._user, on_saved=self._select))
            case "u" | keys.ESCAPE:
                return Pop()
            case "q":
                return Quit()
            case "?":
                return Push(HelpScreen(KEYS))
            case _:
                pass

        if not self._tasks:
            return None
        task = self._tasks[self._selection.index]
        match pressed.lower():
            case keys.ENTER:
                return Push(TaskDetailsScreen(self._services, self._user, task))
            case "e":
                return Push(TaskForm(self._services, self._user, task))
            case "c":
                toggle_completed(self._services, self._user, task)
                self.refresh()
            case "d":
                return Push(
                    ConfirmScreen(
                        f'Delete "{task.title}"?',
                        lambda: self._services.tasks.delete_task(self._user.id, task.id),
                    )
                )
            case _:
                self._selection.handle(pressed, len(self._tasks))
        return None

    def _select(self, saved: TaskView) -> None:
        self.refresh()
        self._selection.index = [task.id for task in self._tasks].index(saved.id)
