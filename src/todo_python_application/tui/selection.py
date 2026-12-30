from . import keys


class Selection:
    """Which row of a list is selected, and which rows fit on the screen."""

    def __init__(self) -> None:
        self.index = 0
        self._first_visible = 0

    def handle(self, pressed: str, count: int) -> None:
        if pressed == keys.UP:
            self.index -= 1
        elif pressed == keys.DOWN:
            self.index += 1
        elif pressed == keys.HOME:
            self.index = 0
        elif pressed == keys.END:
            self.index = count - 1
        self.clamp(count)

    def clamp(self, count: int) -> None:
        """Keep the selection inside the list, for example after a delete."""
        self.index = max(0, min(self.index, count - 1))

    def visible(self, count: int, height: int) -> range:
        """The rows to draw, scrolled so that the selected row is among them."""
        height = max(1, height)
        first = min(self._first_visible, self.index)
        first = max(first, self.index - height + 1)
        self._first_visible = max(0, min(first, count - height))
        return range(self._first_visible, min(count, self._first_visible + height))
