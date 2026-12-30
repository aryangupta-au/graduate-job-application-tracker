from dataclasses import dataclass, field, asdict
from datetime import date
from enum import Enum
from .dates import format_date

class Stage(str, Enum):
    SAVED = "saved"
    APPLIED = "applied"
    SCREENING = "screening"
    INTERVIEW = "interview"
    OFFER = "offer"
    REJECTED = "rejected"

# Order used for funnel reporting. Rejected is an outcome, not a funnel step.
FUNNEL_ORDER = [Stage.SAVED, Stage.APPLIED, Stage.SCREENING, Stage.INTERVIEW, Stage.OFFER]

@dataclass
class JobListing:
    title: str
    company: str
    location: str = "Australia"
    role_type: str = "software-developer"
    description: str = ""
    url: str = ""
    source: str = "manual"
    salary_min: int | None = None
    salary_max: int | None = None
    closing_date: date | None = None
    id: int | None = None
    synthetic: bool = False

    def dedupe_key(self):
        return (self.company.strip().lower(), self.title.strip().lower(), self.url.strip().lower())

    def to_dict(self):
        d = asdict(self); d["closing_date"] = format_date(self.closing_date); return d

@dataclass
class Application:
    job_id: int
    stage: Stage = Stage.SAVED
    applied_date: date | None = None
    deadline: date | None = None
    resume_version: str = ""
    cover_letter_version: str = ""
    notes: str = ""
    last_contact_date: date | None = None
    created_date: date | None = None
    updated_date: date | None = None
    id: int | None = None

    def to_dict(self):
        d = asdict(self); d["stage"] = self.stage.value
        for k in ("applied_date", "deadline", "last_contact_date", "created_date", "updated_date"):
            d[k] = format_date(getattr(self, k))
        return d

@dataclass
class StageEvent:
    application_id: int
    from_stage: str | None
    to_stage: str
    event_date: date
    note: str = ""
    id: int | None = None
    def to_dict(self):
        d = asdict(self); d["event_date"] = format_date(self.event_date); return d

@dataclass
class Contact:
    name: str
    company: str = ""
    role: str = ""
    email: str = ""
    relationship: str = "referral"
    notes: str = ""
    last_contact_date: date | None = None
    id: int | None = None
    def to_dict(self):
        d = asdict(self); d["last_contact_date"] = format_date(self.last_contact_date); return d

@dataclass
class ResumeVersion:
    label: str
    focus: str = ""
    file_name: str = ""
    created_date: date | None = None
    notes: str = ""
    id: int | None = None
    def to_dict(self):
        d = asdict(self); d["created_date"] = format_date(self.created_date); return d

@dataclass
class InterviewNote:
    application_id: int
    round_name: str = "interview"
    scheduled_date: date | None = None
    interviewers: str = ""
    questions_asked: list = field(default_factory=list)
    preparation_notes: str = ""
    outcome: str = ""
    id: int | None = None
    def to_dict(self):
        d = asdict(self); d["scheduled_date"] = format_date(self.scheduled_date); return d

@dataclass
class CandidateProfile:
    name: str = "Candidate"
    target_roles: list = field(default_factory=list)
    locations: list = field(default_factory=list)
    skills: list = field(default_factory=list)
    def to_dict(self):
        return asdict(self)
