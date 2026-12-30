from ..database.database_code import DatabaseCore
from ..database.models import User
from .errors import NotFoundError, ValidationError
from .views import UserView


class UserService:
    def __init__(self, database: DatabaseCore) -> None:
        self._database = database

    def list_users(self) -> list[UserView]:
        with self._database as repos:
            return [UserView.from_model(user) for user in repos.users.list_all()]

    def create_user(self, first_name: str, last_name: str) -> UserView:
        first_name, last_name = first_name.strip(), last_name.strip()
        if not first_name or not last_name:
            raise ValidationError("First and last name are required")

        with self._database as repos:
            user = repos.users.add(User(first_name=first_name, last_name=last_name))
            return UserView.from_model(user)

    def delete_user(self, user_id: int) -> None:
        """Hide the user and all of their tasks."""
        with self._database as repos:
            user = repos.users.get(user_id)
            if user is None:
                raise NotFoundError("That user no longer exists")
            repos.users.remove(user)
