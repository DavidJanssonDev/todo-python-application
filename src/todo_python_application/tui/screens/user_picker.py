from rich.console import Group, RenderableType
from rich.table import Table
from rich.text import Text

from ...services import Services, UserView
from .. import keys
from ..selection import Selection
from ..theme import heading
from .base import Push, Quit, Result, Screen
from .confirm import ConfirmScreen
from .form import UserForm
from .help import HelpScreen
from .task_list import TaskListScreen

KEYS = [
    ("Up/Down", "Move"),
    ("Enter", "Choose the user"),
    ("a", "Add a user"),
    ("d", "Delete the user and their tasks"),
    ("q", "Quit"),
]

LINES_ABOVE_ROWS = 2  # The heading and an empty line.


class UserPickerScreen(Screen):
    """The first screen: whose tasks to work with."""

    def __init__(self, services: Services) -> None:
        self._services = services
        self._users: list[UserView] = []
        self._selection = Selection()

    def start(self) -> Result:
        self.refresh()
        return None if self._users else self._new_user()

    def refresh(self) -> None:
        self._users = self._services.users.list_users()
        self._selection.clamp(len(self._users))

    def render(self, height: int) -> RenderableType:
        title = heading("Who are you?")
        if not self._users:
            return Group(title, Text("  No users yet. Press a to add one.", style="muted"))

        table = Table(box=None, show_header=False, expand=True, padding=(0, 2, 0, 0))
        table.add_column(width=1)
        table.add_column(ratio=1, no_wrap=True, overflow="ellipsis")
        for index in self._selection.visible(len(self._users), height - LINES_ABOVE_ROWS):
            selected = index == self._selection.index
            table.add_row(
                ">" if selected else "",
                Text(self._users[index].full_name),
                style="selected" if selected else None,
            )
        return Group(title, table)

    def handle(self, pressed: str) -> Result:
        match pressed.lower():
            case "a":
                return self._new_user()
            case "q":
                return Quit()
            case "?":
                return Push(HelpScreen(KEYS))
            case _:
                pass

        if not self._users:
            return None
        user = self._users[self._selection.index]
        match pressed.lower():
            case keys.ENTER:
                return Push(TaskListScreen(self._services, user))
            case "d":
                return Push(
                    ConfirmScreen(
                        f"Delete {user.full_name} and all of their tasks?",
                        lambda: self._services.users.delete_user(user.id),
                    )
                )
            case _:
                self._selection.handle(pressed, len(self._users))
        return None

    def _new_user(self) -> Result:
        return Push(UserForm(self._services, self._select))

    def _select(self, saved: UserView) -> None:
        self.refresh()
        self._selection.index = [user.id for user in self._users].index(saved.id)
