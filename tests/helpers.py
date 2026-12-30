import sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from jobtracker.db import connect, initialise
from jobtracker.repository import Repository

TODAY = date(2027, 1, 15)

def make_repo():
    return Repository(initialise(connect(":memory:")))

def add_job(repo, title="Graduate Software Developer", company="Example Co (synthetic)",
            role_type="software-developer", location="Melbourne VIC",
            description="Python React SQL Docker Git REST API testing", closing="2027-01-20"):
    return repo.add_job({"title": title, "company": company, "role_type": role_type,
        "location": location, "description": description, "closing_date": closing,
        "synthetic": "true", "source": "synthetic-sample"})
