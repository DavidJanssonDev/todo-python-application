from abc import ABC, abstractmethod
from dataclasses import dataclass

from rich.console import RenderableType


class Screen(ABC):
    """One full view of the app."""

    def start(self) -> "Result":
        """Called once, on the first screen of the app."""
        self.refresh()
        return None

    def refresh(self) -> None:
        """Load data again. Called each time the screen comes to the top."""

    @abstractmethod
    def render(self, height: int) -> RenderableType:
        """What to draw, using at most `height` lines."""

    @abstractmethod
    def handle(self, pressed: str) -> "Result":
        """React to one key press."""


@dataclass(frozen=True)
class Push:
    """Open a screen on top of this one."""

    screen: Screen


@dataclass(frozen=True)
class Pop:
    """Close this screen and go back to the one below."""


@dataclass(frozen=True)
class Quit:
    """Leave the app."""


# None means: stay on this screen.
type Result = Push | Pop | Quit | None
