from dataclasses import dataclass
import os

@dataclass(frozen=True)
class Settings:
    database_path: str = "jobtracker.db"
    api_token: str = ""
    follow_up_after_days: int = 7
    deadline_warning_days: int = 5

    @classmethod
    def from_env(cls):
        return cls(
            database_path=os.environ.get("JOBTRACKER_DB", "jobtracker.db"),
            api_token=os.environ.get("JOBTRACKER_API_TOKEN", ""),
            follow_up_after_days=int(os.environ.get("JOBTRACKER_FOLLOW_UP_DAYS", "7")),
            deadline_warning_days=int(os.environ.get("JOBTRACKER_DEADLINE_DAYS", "5")),
        )
