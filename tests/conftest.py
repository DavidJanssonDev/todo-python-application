from collections.abc import Iterator
from pathlib import Path

import pytest

from todo_python_application.database.database_code import DatabaseCore
from todo_python_application.services import Services


@pytest.fixture
def services(tmp_path: Path) -> Iterator[Services]:
    database = DatabaseCore(str(tmp_path / "test.db"))
    database.create_tables()
    yield Services(database)
    database.engine.dispose()
