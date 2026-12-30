"""Interview preparation: a small original question bank plus note helpers."""

QUESTION_BANK = [
    {"category": "behavioural", "question": "Tell me about a project you built end to end. What was hardest?",
     "focus": "Use STAR: situation, task, action, result. Name the stack and a real trade-off."},
    {"category": "behavioural", "question": "Describe a time you received critical feedback on your code.",
     "focus": "Show you listened, changed something concrete, and verified the fix."},
    {"category": "technical", "question": "How would you design a REST API for a job application tracker?",
     "focus": "Resources, status codes, validation, authentication, pagination, tests."},
    {"category": "technical", "question": "Explain the difference between a list and a dictionary/set and when each wins.",
     "focus": "Lookup cost, ordering, memory, and a practical example."},
    {"category": "technical", "question": "How do you debug a failing test you did not write?",
     "focus": "Reproduce, read the assertion, isolate, check recent changes, fix the cause."},
    {"category": "networking", "question": "Walk through what happens when a browser loads a website.",
     "focus": "DNS, TCP, TLS, HTTP, rendering. Mention caching and failure points."},
    {"category": "networking", "question": "How would you troubleshoot a user who cannot reach an internal system?",
     "focus": "Layered approach: link, IP, gateway, DNS, firewall, service, permissions."},
    {"category": "cybersecurity", "question": "What are the first steps after a suspected phishing click?",
     "focus": "Contain, preserve evidence, reset credentials, check sessions, escalate, communicate."},
    {"category": "cybersecurity", "question": "Explain least privilege with an example from a small business.",
     "focus": "Role-based access, MFA, auditing, removing standing admin rights."},
    {"category": "it-support", "question": "A staff member says the printer stopped working before a deadline. What do you do?",
     "focus": "Empathy, quick checks, workaround first, then root cause and documentation."},
    {"category": "health-tech", "question": "How would you handle sensitive resident/client data in an application?",
     "focus": "Privacy, access control, audit logs, backups, Australian Privacy Principles awareness."},
    {"category": "graduate", "question": "Why do you want this role, and what will you learn in the first 90 days?",
     "focus": "Tie the role to your projects and degree; give a realistic learning plan."},
]

def questions_for(category=None):
    if category is None:
        return list(QUESTION_BANK)
    return [q for q in QUESTION_BANK if q["category"] == category]

def categories():
    return sorted({q["category"] for q in QUESTION_BANK})

def preparation_checklist(application, job, questions):
    return {
        "company": job.company if job else "",
        "role": job.title if job else "",
        "stage": application.stage.value,
        "checklist": [
            "Re-read the advertisement and map each requirement to a project example.",
            "Prepare two STAR stories with measurable, honest outcomes.",
            "Practise the questions below out loud, timed.",
            "Prepare three questions about the team, stack and graduate support.",
            "Confirm interview time, link/location and interviewer names.",
        ],
        "practice_questions": questions,
    }
