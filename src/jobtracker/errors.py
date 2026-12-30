class TrackerError(Exception):
    """Base error with a stable machine-readable code."""
    code = "tracker_error"
class ValidationError(TrackerError):
    code = "validation_error"
class NotFoundError(TrackerError):
    code = "not_found"
class InvalidTransitionError(TrackerError):
    code = "invalid_transition"
class AuthenticationError(TrackerError):
    code = "authentication_error"
class DuplicateError(TrackerError):
    code = "duplicate"
