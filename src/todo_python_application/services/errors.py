class ServiceError(Exception):
    """An expected problem whose message can be shown to the user."""


class ValidationError(ServiceError):
    """The given values cannot be saved."""


class NotFoundError(ServiceError):
    """The item does not exist, or belongs to another user."""
