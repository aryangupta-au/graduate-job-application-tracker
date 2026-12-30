from .dates import days_until, is_overdue
from .models import Stage

ACTIVE_STAGES = {Stage.SAVED, Stage.APPLIED, Stage.SCREENING, Stage.INTERVIEW}

def deadline_reminders(repo, today, warning_days=5):
    """Closing/deadline reminders for active applications, soonest first."""
    reminders = []
    jobs = {j.id: j for j in repo.list_jobs()}
    for app in repo.list_applications():
        if app.stage not in ACTIVE_STAGES:
            continue
        deadline = app.deadline or (jobs[app.job_id].closing_date if app.job_id in jobs else None)
        if deadline is None:
            continue
        remaining = days_until(deadline, today)
        if remaining <= warning_days:
            job = jobs.get(app.job_id)
            reminders.append({
                "application_id": app.id, "stage": app.stage.value,
                "company": job.company if job else "", "title": job.title if job else "",
                "deadline": deadline.isoformat(), "days_remaining": remaining,
                "status": "overdue" if is_overdue(deadline, today) else "due-soon",
            })
    return sorted(reminders, key=lambda r: (r["days_remaining"], r["company"]))

def follow_up_reminders(repo, today, after_days=7):
    """Applied/screening applications with no recorded contact for a while."""
    reminders = []
    jobs = {j.id: j for j in repo.list_jobs()}
    for app in repo.list_applications():
        if app.stage not in {Stage.APPLIED, Stage.SCREENING}:
            continue
        reference = app.last_contact_date or app.applied_date or app.updated_date
        if reference is None:
            continue
        quiet_days = (today - reference).days
        if quiet_days >= after_days:
            job = jobs.get(app.job_id)
            reminders.append({
                "application_id": app.id, "stage": app.stage.value,
                "company": job.company if job else "", "title": job.title if job else "",
                "days_since_contact": quiet_days,
                "suggested_action": "Send a polite follow-up email referencing the role and application date.",
            })
    return sorted(reminders, key=lambda r: -r["days_since_contact"])

def all_reminders(repo, today, warning_days=5, follow_up_days=7):
    return {"today": today.isoformat(),
            "deadlines": deadline_reminders(repo, today, warning_days),
            "follow_ups": follow_up_reminders(repo, today, follow_up_days)}
