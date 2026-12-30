import hmac
from .errors import AuthenticationError

def token_is_valid(provided, expected):
    """Constant-time token check. No configured token means local-only mode."""
    if not expected:
        return True
    if not provided:
        return False
    return hmac.compare_digest(str(provided), str(expected))

def require_token(provided, expected):
    if not token_is_valid(provided, expected):
        raise AuthenticationError("A valid API token is required for this action")
    return True

def bearer_token(header_value):
    if not header_value:
        return ""
    parts = str(header_value).split(None, 1)
    return parts[1].strip() if len(parts) == 2 and parts[0].lower() == "bearer" else ""
