"""Domain/service-layer exceptions decoupled from HTTP."""


class AppError(Exception):
    """Base application error."""


class NotFoundError(AppError):
    """Requested resource does not exist."""


class ConflictError(AppError):
    """Resource already exists / unique constraint violated."""


class AuthError(AppError):
    """Authentication or authorization failed."""
