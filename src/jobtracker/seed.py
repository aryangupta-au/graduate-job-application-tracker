"""Synthetic demonstration data. Every sample advertisement is labelled
synthetic; companies below are invented for demonstration only."""
from datetime import timedelta
from .pipeline import transition

SAMPLE_JOBS = [
    {"title": "Graduate Software Developer", "company": "Example Health Systems (synthetic)",
     "location": "Melbourne VIC", "role_type": "software-developer", "synthetic": "true",
     "description": "Build web applications with Python, TypeScript, React and PostgreSQL. "
                    "REST API design, unit testing, Git and Docker in an Agile team.",
     "source": "synthetic-sample"},
    {"title": "IT Support Officer (Graduate)", "company": "Example Council Services (synthetic)",
     "location": "Melbourne VIC", "role_type": "it-support", "synthetic": "true",
     "description": "Service desk support, Microsoft 365, Active Directory, Linux basics, "
                    "networking fundamentals and strong communication skills.",
     "source": "synthetic-sample"},
    {"title": "Graduate Cybersecurity Analyst", "company": "Example Security Group (synthetic)",
     "location": "Sydney NSW", "role_type": "cybersecurity", "synthetic": "true",
     "description": "SIEM monitoring, incident response, networking, Linux and Python "
                    "automation for a security operations team.",
     "source": "synthetic-sample"},
    {"title": "Junior Full-Stack Developer", "company": "Example Aged Care Tech (synthetic)",
     "location": "Remote (Australia)", "role_type": "health-tech", "synthetic": "true",
     "description": "React and Node.js applications with SQL, REST APIs, Docker, "
                    "GitHub Actions CI/CD and careful handling of sensitive client data.",
     "source": "synthetic-sample"},
    {"title": "Network Support Graduate", "company": "Example Networks (synthetic)",
     "location": "Brisbane QLD", "role_type": "network-support", "synthetic": "true",
     "description": "TCP/IP, DNS, DHCP, routing and switching support with Python scripting "
                    "and IT support documentation.",
     "source": "synthetic-sample"},
]

def seed_demo(repo, today):
    """Create a small, deterministic demonstration pipeline relative to today."""
    jobs = []
    for index, row in enumerate(SAMPLE_JOBS):
        data = dict(row)
        data["closing_date"] = (today + timedelta(days=3 + index * 4)).isoformat()
        jobs.append(repo.add_job(data))
    repo.add_resume_version("software-v3", focus="Software developer",
                            file_name="Aryan_Gupta_Software_Developer_Resume.pdf",
                            created_date=today - timedelta(days=20))
    repo.add_resume_version("it-support-v1", focus="IT support / service desk",
                            created_date=today - timedelta(days=15))
    first = repo.add_application(jobs[0].id, today - timedelta(days=12),
                                 deadline=today + timedelta(days=3), resume_version="software-v3")
    transition(repo, first.id, "applied", today - timedelta(days=11), resume_version="software-v3")
    transition(repo, first.id, "screening", today - timedelta(days=6))
    second = repo.add_application(jobs[1].id, today - timedelta(days=10),
                                  deadline=today + timedelta(days=7), resume_version="it-support-v1")
    transition(repo, second.id, "applied", today - timedelta(days=9), resume_version="it-support-v1")
    third = repo.add_application(jobs[2].id, today - timedelta(days=4),
                                 deadline=today + timedelta(days=11), resume_version="software-v3")
    contact = repo.add_contact("Example Referral Contact (synthetic)",
                               company="Example Health Systems (synthetic)",
                               role="Engineering Manager", relationship="referral",
                               last_contact_date=today - timedelta(days=2))
    repo.link_contact(first.id, contact.id)
    repo.add_interview_note(first.id, round_name="phone screening",
                            scheduled_date=today + timedelta(days=2),
                            preparation_notes="Prepare project STAR stories and API design answer.")
    return {"jobs": len(jobs), "applications": 3, "contacts": 1,
            "note": "All sample advertisements and contacts are synthetic."}
