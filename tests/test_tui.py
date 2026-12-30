from io import StringIO

from rich.console import Console

from todo_python_application.services import ProgressStatus, Services
from todo_python_application.tui import App, keys
from todo_python_application.tui.selection import Selection
from todo_python_application.tui.text_field import TextField


def run(services: Services, *presses: str, height: int = 24) -> list[str]:
    """Run the app with scripted keys and return what was drawn before each key.

    Running out of keys acts like Ctrl+C.
    """
    output = StringIO()
    console = Console(
        file=output, force_terminal=True, color_system=None, width=80, height=height,
        legacy_windows=False,
    )
    remaining = iter(presses)
    frames: list[str] = []

    def read_key() -> str:
        frames.append(output.getvalue())
        output.seek(0)
        output.truncate()
        try:
            return next(remaining)
        except StopIteration:
            raise KeyboardInterrupt from None

    App(services, console, read_key).run()
    return frames


def test_full_flow(services: Services) -> None:
    run(services, *"Anna", keys.TAB, *"Åberg", keys.ENTER, "q")
    [user] = services.users.list_users()
    assert user.full_name == "Anna Åberg"

    run(
        services, keys.ENTER, "a",
        *"quit q", keys.TAB, *"text", keys.TAB, keys.RIGHT, keys.TAB, *"home, work",
        keys.ENTER, "q",
    )
    [task] = services.tasks.list_tasks(user.id)
    assert (task.title, task.description) == ("quit q", "text")
    assert task.status is ProgressStatus.IN_PROGRESS
    assert task.categories == ("home", "work")

    run(services, keys.ENTER, "e", "!", keys.ENTER, "C", "q")
    [task] = services.tasks.list_tasks(user.id)
    assert (task.title, task.status) == ("quit q!", ProgressStatus.COMPLETED)

    run(services, keys.ENTER, "c", "d", "n", "q")
    [task] = services.tasks.list_tasks(user.id)
    assert task.status is ProgressStatus.PLANNING

    run(services, keys.ENTER, "d", "y", "q")
    assert services.tasks.list_tasks(user.id) == []


def test_details_help_and_switching_user(services: Services) -> None:
    anna = services.users.create_user("Anna", "Berg")
    services.users.create_user("Bo", "Ek")
    services.tasks.create_task(anna.id, "[red]Milk", "Oat")

    frames = run(
        services, keys.ENTER, keys.ENTER, "c", "?", "x", keys.ESCAPE, "u", keys.DOWN, keys.ENTER
    )

    assert "Who are you?" in frames[0]
    assert "[red]Milk" in frames[1]
    assert "Oat" in frames[2]
    assert "Completed" in frames[3]
    assert "Keys" in frames[4]
    assert "Who are you?" in frames[7]
    assert "Bo Ek" in frames[9] and "No tasks yet" in frames[9]


def test_error_keeps_the_form_open(services: Services) -> None:
    services.users.create_user("Anna", "Berg")
    frames = run(services, keys.ENTER, "a", keys.ENTER, "x")
    assert "A task needs a title" in frames[3] and "New task" in frames[3]
    assert "A task needs a title" not in frames[4]


def test_new_task_is_selected_in_a_scrolling_list(services: Services) -> None:
    user = services.users.create_user("Anna", "Berg")
    for number in range(30):
        services.tasks.create_task(user.id, f"Task {number:02}")
    frames = run(services, keys.ENTER, "a", *"New", keys.ENTER, height=10)
    assert "Task 00" in frames[1] and "Task 29" not in frames[1]
    assert "New" in frames[-1] and "Task 29" in frames[-1] and "Task 00" not in frames[-1]


def test_text_field_editing() -> None:
    field = TextField("Title", "bc")
    for pressed in (keys.HOME, "å", keys.END, "q", keys.LEFT, keys.BACKSPACE, keys.DELETE, keys.UP):
        field.handle(pressed)
    assert (field.value, field.cursor) == ("åb", 2)


def test_selection_stays_visible() -> None:
    selection = Selection()
    selection.handle(keys.UP, 10)
    assert selection.index == 0
    selection.handle(keys.END, 10)
    assert list(selection.visible(10, 3)) == [7, 8, 9]
    selection.clamp(2)
    assert list(selection.visible(2, 3)) == [0, 1]
