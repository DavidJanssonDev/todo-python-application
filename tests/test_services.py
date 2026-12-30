import pytest

from todo_python_application.services import (
    NotFoundError,
    ProgressStatus,
    Services,
    ValidationError,
)


def test_create_and_list_users(services: Services) -> None:
    user = services.users.create_user(" Anna ", "Berg")

    assert user.full_name == "Anna Berg"
    assert services.users.list_users() == [user]


@pytest.mark.parametrize(("first", "last"), [("", "Berg"), ("Anna", "  ")])
def test_user_needs_both_names(services: Services, first: str, last: str) -> None:
    with pytest.raises(ValidationError):
        services.users.create_user(first, last)


def test_deleted_user_is_hidden_with_their_tasks(services: Services) -> None:
    user = services.users.create_user("Anna", "Berg")
    services.tasks.create_task(user.id, "Buy milk")

    services.users.delete_user(user.id)

    assert services.users.list_users() == []
    assert services.tasks.list_tasks(user.id) == []
    with pytest.raises(NotFoundError):
        services.tasks.create_task(user.id, "Too late")


def test_task_lifecycle(services: Services) -> None:
    user = services.users.create_user("Anna", "Berg")
    task = services.tasks.create_task(user.id, " Buy milk ", categories=["home", " shop", "home", ""])
    assert (task.title, task.description) == ("Buy milk", None)
    assert task.status is ProgressStatus.PLANNING
    assert task.categories == ("home", "shop")

    done = services.tasks.update_task(
        user.id, task.id, "Buy oat milk", "Two", ProgressStatus.COMPLETED, ["shop"]
    )
    assert (done.title, done.description, done.categories) == ("Buy oat milk", "Two", ("shop",))
    assert done.completed_at is not None

    edited = services.tasks.update_task(
        user.id, task.id, "Buy tea", "", ProgressStatus.COMPLETED, []
    )
    assert edited.completed_at == done.completed_at

    reopened = services.tasks.set_status(user.id, task.id, ProgressStatus.IN_PROGRESS)
    assert reopened.completed_at is None
    assert services.tasks.list_tasks(user.id) == [reopened]

    services.tasks.delete_task(user.id, task.id)
    assert services.tasks.list_tasks(user.id) == []


def test_task_can_be_created_as_completed(services: Services) -> None:
    user = services.users.create_user("Anna", "Berg")
    task = services.tasks.create_task(user.id, "Done", status=ProgressStatus.COMPLETED)
    assert task.completed_at is not None


def test_tasks_share_categories(services: Services) -> None:
    user = services.users.create_user("Anna", "Berg")
    # The category name is unique, so a duplicate would raise an error here.
    first = services.tasks.create_task(user.id, "One", categories=["home"])
    second = services.tasks.create_task(user.id, "Two", categories=["home"])
    assert first.categories == second.categories == ("home",)


def test_title_is_required(services: Services) -> None:
    user = services.users.create_user("Anna", "Berg")
    with pytest.raises(ValidationError):
        services.tasks.create_task(user.id, "  ")


def test_users_cannot_reach_each_others_tasks(services: Services) -> None:
    anna = services.users.create_user("Anna", "Berg")
    bo = services.users.create_user("Bo", "Ek")
    task = services.tasks.create_task(anna.id, "Private")

    assert services.tasks.list_tasks(bo.id) == []
    with pytest.raises(NotFoundError):
        services.tasks.get_task(bo.id, task.id)
    with pytest.raises(NotFoundError):
        services.tasks.update_task(bo.id, task.id, "Mine", "", task.status, [])
    with pytest.raises(NotFoundError):
        services.tasks.set_status(bo.id, task.id, ProgressStatus.COMPLETED)
    with pytest.raises(NotFoundError):
        services.tasks.delete_task(bo.id, task.id)
    assert services.tasks.list_tasks(anna.id) == [task]
