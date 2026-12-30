from rich.console import Group, RenderableType
from rich.table import Table

from ..theme import heading
from .base import Pop, Result, Screen

FORM_KEYS = [
    ("Tab, Up/Down", "Change field"),
    ("Left/Right", "Move the cursor, or change the status"),
    ("Enter", "Save"),
    ("Esc", "Cancel"),
]


class HelpScreen(Screen):
    """Lists the keys of the screen it was opened from. Any key closes it."""

    def __init__(self, screen_keys: list[tuple[str, str]]) -> None:
        self._screen_keys = screen_keys

    def render(self, height: int) -> RenderableType:
        table = Table(box=None, show_header=False, padding=(0, 3, 0, 0))
        table.add_column(style="label", no_wrap=True)
        table.add_column()
        for name, description in self._screen_keys:
            table.add_row(name, description)
        table.add_row()
        table.add_row("In forms")
        for name, description in FORM_KEYS:
            table.add_row(name, description)
        return Group(heading("Keys"), table)

    def handle(self, pressed: str) -> Result:
        return Pop()
