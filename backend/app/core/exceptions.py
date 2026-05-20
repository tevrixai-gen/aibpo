class NotFoundException(Exception):
    pass


class ValidationException(Exception):
    pass


class PermissionDeniedException(Exception):
    pass


class RateLimitException(Exception):
    pass