from collections.abc import Callable

from rich.console import Console, Group, RenderableType
from rich.live import Live
from rich.text import Text

from ..services import Services, ServiceError
from .keys import read_key
from .screens import Pop, Push, Quit, Result, Screen, UserPickerScreen
from .theme import THEME

ERROR_LINES = 2


class App:
    """Draws the top screen, waits for a key and gives the key to that screen."""

    def __init__(
        self,
        services: Services,
        console: Console | None = None,
        read_key: Callable[[], str] = read_key,
    ) -> None:
        self._console = console or Console()
        self._read_key = read_key
        self._screens: list[Screen] = [UserPickerScreen(services)]
        self._error: str | None = None

    def run(self) -> None:
        self._console.push_theme(THEME)
        try:
            with Live(console=self._console, screen=True, auto_refresh=False) as live:
                self._attempt(self._screens[-1].start)
                while self._screens:
                    live.update(self._render(), refresh=True)
                    pressed = self._read_key()
                    self._error = None
                    self._attempt(lambda: self._screens[-1].handle(pressed))
        except KeyboardInterrupt:
            pass  # Ctrl+C is a normal way to leave the app.
        finally:
            self._console.pop_theme()

    def _attempt(self, action: Callable[[], Result]) -> None:
        """Run a screen's action, showing expected problems instead of crashing."""
        try:
            self._apply(action())
        except ServiceError as error:
            self._error = str(error)

    def _apply(self, result: Result) -> None:
        match result:
            case Push(screen):
                self._screens.append(screen)
                self._screens[-1].refresh()
            case Pop():
                self._screens.pop()
                if self._screens:
                    self._screens[-1].refresh()
            case Quit():
                self._screens.clear()
            case None:
                pass

    def _render(self) -> RenderableType:
        content = self._screens[-1].render(self._console.height - ERROR_LINES)
        if self._error is None:
            return content
        return Group(content, Text(f"\n{self._error}", style="error"))
