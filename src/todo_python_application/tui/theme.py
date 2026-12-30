from rich.text import Text
from rich.theme import Theme

from ..services import ProgressStatus

THEME = Theme(
    {
        "app.title": "bold cyan",
        "app.user": "bold",
        "muted": "dim",
        "selected": "bold reverse",
        "label": "cyan",
        "cursor": "reverse",
        "error": "bold red",
        "status.planning": "blue",
        "status.in_progress": "yellow",
        "status.completed": "green",
    }
)

STATUS_LABELS = {
    ProgressStatus.PLANNING: "Planning",
    ProgressStatus.IN_PROGRESS: "In progress",
    ProgressStatus.COMPLETED: "Completed",
}


def status_text(status: ProgressStatus) -> Text:
    return Text(STATUS_LABELS[status], style=f"status.{status.name.lower()}")


def heading(subtitle: str = "") -> Text:
    """The line at the top of every screen."""
    return Text.assemble(("Todo", "app.title"), "  ", (subtitle, "app.user"), "\n")
