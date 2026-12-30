import re
from .errors import ValidationError
from .dates import parse_date

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
ROLE_TYPES = {"software-developer", "it-support", "network-support", "cybersecurity",
              "data", "health-tech", "graduate-program", "other"}

def require_text(value, field_name, max_len=300):
    text = str(value or "").strip()
    if not text:
        raise ValidationError(f"{field_name} is required")
    if len(text) > max_len:
        raise ValidationError(f"{field_name} is too long")
    return text

def optional_salary(value, field_name):
    if value in (None, ""):
        return None
    try:
        amount = int(float(str(value).replace(",", "").replace("$", "")))
    except ValueError as exc:
        raise ValidationError(f"{field_name} must be a number") from exc
    if amount < 0:
        raise ValidationError(f"{field_name} must not be negative")
    return amount

def validate_job_row(row):
    """Normalise one imported/manual job row or raise ValidationError."""
    title = require_text(row.get("title"), "title")
    company = require_text(row.get("company"), "company")
    role_type = str(row.get("role_type") or "other").strip().lower()
    if role_type not in ROLE_TYPES:
        raise ValidationError(f"Unknown role_type: {role_type}")
    salary_min = optional_salary(row.get("salary_min"), "salary_min")
    salary_max = optional_salary(row.get("salary_max"), "salary_max")
    if salary_min is not None and salary_max is not None and salary_max < salary_min:
        raise ValidationError("salary_max must be >= salary_min")
    url = str(row.get("url") or "").strip()
    if url and not url.startswith(("https://", "http://")):
        raise ValidationError("url must start with http:// or https://")
    return {
        "title": title, "company": company,
        "location": str(row.get("location") or "Australia").strip(),
        "role_type": role_type,
        "description": str(row.get("description") or "").strip(),
        "url": url, "source": str(row.get("source") or "manual").strip(),
        "salary_min": salary_min, "salary_max": salary_max,
        "closing_date": parse_date(row.get("closing_date")),
        "synthetic": str(row.get("synthetic") or "").strip().lower() in {"1", "true", "yes"},
    }

def validate_email(email):
    email = str(email or "").strip()
    if email and not EMAIL_RE.match(email):
        raise ValidationError("email looks invalid")
    return email
