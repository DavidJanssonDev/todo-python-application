from sqlite3 import Connection
from types import TracebackType

from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import Session

from .models import BaseModel
from .repositories.database_repositories import Repositories


class DatabaseCore:
    def __init__(self, database_path: str = "todo_database.db") -> None:

        def _connector() -> Connection:
            connection = Connection(database_path)
            connection.execute("PRAGMA foreign_keys=ON")
            return connection

        self.engine: Engine = create_engine("sqlite://", creator=_connector)
        self._session: Session | None = None

    def create_tables(self) -> None:
        """Create the tables that do not exist yet."""
        BaseModel.metadata.create_all(self.engine)

    def __enter__(self) -> Repositories:
        if self._session is not None:
            raise RuntimeError("This database already has an open session")
        self._session = Session(self.engine)
        return Repositories(self._session)

    def __exit__(self, exc_type: type[BaseException] | None, exc_value: BaseException | None, traceback: TracebackType | None) -> None:
        if self._session is None:
            return

        try:
            if exc_type is None:
                self._session.commit()
            else:
                self._session.rollback()
        finally:
            self._session.close()
            self._session = None
