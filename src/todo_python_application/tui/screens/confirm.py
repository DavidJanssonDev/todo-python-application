from collections.abc import Callable

from rich.console import RenderableType
from rich.text import Text

from .. import keys
from ..theme import heading
from .base import Pop, Result, Screen


class ConfirmScreen(Screen):
    """A yes/no question. The action only runs on `y`."""

    def __init__(self, question: str, action: Callable[[], None]) -> None:
        self._question = question
        self._action = action

    def render(self, height: int) -> RenderableType:
        return Text.assemble(heading(), "\n", self._question, (" (y/n)", "muted"))

    def handle(self, pressed: str) -> Result:
        if pressed.lower() == "y":
            self._action()
            return Pop()
        if pressed.lower() == "n" or pressed == keys.ESCAPE:
            return Pop()
        return None
