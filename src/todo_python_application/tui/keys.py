from readchar import key, readkey

UP = key.UP
DOWN = key.DOWN
LEFT = key.LEFT
RIGHT = key.RIGHT
HOME = key.HOME
END = key.END
ENTER = key.ENTER
ESCAPE = key.ESC
TAB = key.TAB
BACKSPACE = key.BACKSPACE
DELETE = key.DELETE


def read_key() -> str:
    """Wait for one key press. Raises KeyboardInterrupt on Ctrl+C."""
    return readkey()


def is_text(pressed: str) -> bool:
    """True when the key is a character to type, not a command key."""
    return len(pressed) == 1 and pressed.isprintable()
