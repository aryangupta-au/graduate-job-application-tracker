from collections import defaultdict
from .reminders import ACTIVE_STAGES

def deadline_calendar(repo, today, horizon_days=60):
    """Calendar-style grouping of upcoming deadlines by date and month."""
    jobs = {j.id: j for j in repo.list_jobs()}
    by_date = defaultdict(list)
    for app in repo.list_applications():
        if app.stage not in ACTIVE_STAGES:
            continue
        job = jobs.get(app.job_id)
        deadline = app.deadline or (job.closing_date if job else None)
        if deadline is None or (deadline - today).days > horizon_days:
            continue
        by_date[deadline.isoformat()].append({
            "application_id": app.id, "stage": app.stage.value,
            "company": job.company if job else "", "title": job.title if job else "",
            "days_remaining": (deadline - today).days})
    months = defaultdict(int)
    for day, items in by_date.items():
        months[day[:7]] += len(items)
    return {"from": today.isoformat(), "horizon_days": horizon_days,
            "by_date": {day: by_date[day] for day in sorted(by_date)},
            "by_month": {month: months[month] for month in sorted(months)}}

def interview_calendar(repo, today):
    upcoming = [n for n in repo.list_interview_notes()
                if n.scheduled_date and n.scheduled_date >= today]
    return [n.to_dict() for n in upcoming]
