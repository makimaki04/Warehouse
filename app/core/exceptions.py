class AppError(Exception):
    """Basic app error."""

    status_code = 400

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class NotFoundError(AppError):
    """Entity not found error."""

    status_code = 404


class ConflictError(AppError):
    """State conflict error."""

    status_code = 409
