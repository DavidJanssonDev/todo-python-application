from abc import abstractmethod
from collections.abc import Callable, Sequence

from rich.console import Group, RenderableType
from rich.table import Table
from rich.text import Text

from ...services import ProgressStatus, Services, TaskView, UserView
from .. import keys
from ..text_field import TextField
from ..theme import heading, status_text
from .base import Pop, Result, Screen


class StatusField:
    """Left and Right step through the statuses."""

    def __init__(self, label: str, value: ProgressStatus) -> None:
        self.label = label
        self.value = value

    def handle(self, pressed: str) -> None:
        statuses = list(ProgressStatus)
        step = {keys.LEFT: -1, keys.RIGHT: 1}.get(pressed, 0)
        self.value = statuses[(statuses.index(self.value) + step) % len(statuses)]

    def render(self, focused: bool) -> Text:
        status = status_text(self.value)
        return Text.assemble("< ", status, " >") if focused else status


class FormScreen(Screen):
    """Moves between fields and saves. Subclasses decide what saving means."""

    def __init__(self, title: str, fields: Sequence[TextField | StatusField]) -> None:
        self._title = title
        self._fields = fields
        self._focus = 0

    @abstractmethod
    def save(self) -> None:
        """Store the values. A ServiceError keeps the form open."""

    def render(self, height: int) -> RenderableType:
        table = Table(box=None, show_header=False, padding=(0, 2, 0, 0))
        table.add_column(no_wrap=True)
        table.add_column(overflow="fold")
        for index, field in enumerate(self._fields):
            focused = index == self._focus
            label = Text(f"{'>' if focused else ' '} {field.label}", style="label")
            table.add_row(label, field.render(focused))
        return Group(heading(self._title), table)

    def handle(self, pressed: str) -> Result:
        if pressed == keys.ESCAPE:
            return Pop()
        if pressed == keys.ENTER:
            self.save()
            return Pop()
        if pressed in (keys.TAB, keys.DOWN):
            self._focus = (self._focus + 1) % len(self._fields)
        elif pressed == keys.UP:
            self._focus = (self._focus - 1) % len(self._fields)
        else:
            self._fields[self._focus].handle(pressed)
        return None


class UserForm(FormScreen):
    def __init__(self, services: Services, on_saved: Callable[[UserView], None]) -> None:
        self._services = services
        self._on_saved = on_saved
        self._first_name = TextField("First name")
        self._last_name = TextField("Last name")
        super().__init__("New user", [self._first_name, self._last_name])

    def save(self) -> None:
        self._on_saved(
            self._services.users.create_user(self._first_name.value, self._last_name.value)
        )


class TaskForm(FormScreen):
    """Creates a task, or edits `task` when it is given."""

    def __init__(
        self,
        services: Services,
        user: UserView,
        task: TaskView | None = None,
        on_saved: Callable[[TaskView], None] | None = None,
    ) -> None:
        self._services = services
        self._user = user
        self._task = task
        self._on_saved = on_saved
        self._name = TextField("Title", task.title if task else "")
        self._description = TextField("Description", (task.description or "") if task else "")
        self._status = StatusField("Status", task.status if task else ProgressStatus.PLANNING)
        self._categories = TextField(
            "Categories, separated by commas", ", ".join(task.categories) if task else ""
        )
        super().__init__(
            "Edit task" if task else "New task",
            [self._name, self._description, self._status, self._categories],
        )

    def save(self) -> None:
        title, description = self._name.value, self._description.value
        status, categories = self._status.value, self._categories.value.split(",")
        tasks = self._services.tasks
        if self._task is None:
            saved = tasks.create_task(self._user.id, title, description, status, categories)
        else:
            saved = tasks.update_task(
                self._user.id, self._task.id, title, description, status, categories
            )
        if self._on_saved is not None:
            self._on_saved(saved)
