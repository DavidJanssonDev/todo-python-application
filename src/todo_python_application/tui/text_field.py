from rich.text import Text

from . import keys


class TextField:
    """A single line of text that is edited one key press at a time."""

    def __init__(self, label: str, value: str = "") -> None:
        self.label = label
        self.value: str = value
        self.cursor: int = len(value)

    def handle(self, pressed: str) -> None:
        before, after = self.value[: self.cursor], self.value[self.cursor :]
        if keys.is_text(pressed):
            self.value = before + pressed + after
            self.cursor += 1
        elif pressed == keys.BACKSPACE and before:
            self.value = before[:-1] + after
            self.cursor -= 1
        elif pressed == keys.DELETE:
            self.value = before + after[1:]
        elif pressed == keys.LEFT:
            self.cursor = max(0, self.cursor - 1)
        elif pressed == keys.RIGHT:
            self.cursor = min(len(self.value), self.cursor + 1)
        elif pressed == keys.HOME:
            self.cursor = 0
        elif pressed == keys.END:
            self.cursor = len(self.value)

    def render(self, focused: bool) -> Text:
        if not focused:
            return Text(self.value)
        under_cursor = self.value[self.cursor : self.cursor + 1] or " "
        return Text.assemble(
            self.value[: self.cursor],
            (under_cursor, "cursor"),
            self.value[self.cursor + 1 :],
        )
