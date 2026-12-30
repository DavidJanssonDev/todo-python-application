from .database.database_code import DatabaseCore
from .services import Services
from .tui import App


def main() -> None:
    database = DatabaseCore()
    database.create_tables()
    App(Services(database)).run()
