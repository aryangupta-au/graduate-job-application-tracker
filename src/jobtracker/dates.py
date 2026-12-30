from datetime import date, timedelta
from .errors import ValidationError

def parse_date(value):
    """Parse an ISO date (YYYY-MM-DD); return None for empty input."""
    if value is None or value == "":
        return None
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value).strip())
    except ValueError as exc:
        raise ValidationError(f"Invalid ISO date: {value!r}") from exc

def format_date(value):
    return value.isoformat() if value else None

def days_between(start, end):
    return (end - start).days

def add_days(value, days):
    return value + timedelta(days=days)

def is_overdue(deadline, today):
    return deadline is not None and deadline < today

def days_until(deadline, today):
    return None if deadline is None else (deadline - today).days
