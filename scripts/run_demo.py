"""End-to-end demonstration with labelled synthetic data."""
import json, sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from jobtracker.analytics import summary
from jobtracker.db import connect, initialise
from jobtracker.reminders import all_reminders
from jobtracker.repository import Repository
from jobtracker.seed import seed_demo
from jobtracker.skill_gap import skill_gap

def main():
    today = date(2027, 1, 15)
    repo = Repository(initialise(connect(":memory:")))
    print(json.dumps(seed_demo(repo, today), indent=2))
    print(json.dumps(summary(repo, today)["funnel"], indent=2))
    print(json.dumps(all_reminders(repo, today), indent=2))
    gap = skill_gap(repo.list_jobs(), ["Python", "TypeScript", "React", "SQL", "Docker", "Git"])
    print(json.dumps({"coverage_percent": gap["coverage_percent"], "top_gap": gap["top_gap"]}, indent=2))

if __name__ == "__main__":
    main()
