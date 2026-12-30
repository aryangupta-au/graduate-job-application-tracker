from collections import Counter, defaultdict
from .models import Stage, FUNNEL_ORDER

def _reached_stages(events):
    """Highest funnel stage each application has reached, from its history."""
    reached = {}
    order = {stage.value: i for i, stage in enumerate(FUNNEL_ORDER)}
    for event in events:
        if event.to_stage in order:
            current = reached.get(event.application_id, -1)
            reached[event.application_id] = max(current, order[event.to_stage])
    return reached

def funnel(repo):
    applications = repo.list_applications()
    reached = _reached_stages(repo.list_stage_events())
    counts = {}
    for index, stage in enumerate(FUNNEL_ORDER):
        counts[stage.value] = sum(1 for a in applications if reached.get(a.id, -1) >= index)
    conversions = {}
    for previous, current in zip(FUNNEL_ORDER, FUNNEL_ORDER[1:]):
        base = counts[previous.value]
        conversions[f"{previous.value}_to_{current.value}_percent"] = (
            round(100 * counts[current.value] / base, 1) if base else None)
    return {"reached": counts, "conversion_percent": conversions,
            "currently_rejected": sum(1 for a in applications if a.stage == Stage.REJECTED),
            "total_applications": len(applications)}

def _response_rate(rows):
    # A response means the application moved beyond "applied" at some point,
    # or was rejected after applying (the employer did respond).
    applied = [r for r in rows if r["reached_index"] >= 1]
    responded = [r for r in applied if r["reached_index"] >= 2 or r["stage"] == Stage.REJECTED.value]
    return {"applications": len(rows), "applied": len(applied), "responded": len(responded),
            "response_rate_percent": round(100 * len(responded) / len(applied), 1) if applied else None}

def response_by(repo, field):
    """Response rate grouped by job field: role_type or location."""
    if field not in {"role_type", "location"}:
        raise ValueError("field must be role_type or location")
    jobs = {j.id: j for j in repo.list_jobs()}
    reached = _reached_stages(repo.list_stage_events())
    groups = defaultdict(list)
    for app in repo.list_applications():
        job = jobs.get(app.job_id)
        key = getattr(job, field) if job else "unknown"
        groups[key].append({"reached_index": reached.get(app.id, -1), "stage": app.stage.value})
    return {key: _response_rate(rows) for key, rows in sorted(groups.items())}

def time_in_stage(repo, today):
    """Average days spent in each stage, from stage-event history."""
    events_by_app = defaultdict(list)
    for event in repo.list_stage_events():
        events_by_app[event.application_id].append(event)
    totals, counts = Counter(), Counter()
    for events in events_by_app.values():
        for current, following in zip(events, events[1:]):
            days = (following.event_date - current.event_date).days
            totals[current.to_stage] += days; counts[current.to_stage] += 1
        if events:
            last = events[-1]
            totals[last.to_stage] += (today - last.event_date).days
            counts[last.to_stage] += 1
    return {stage: {"average_days": round(totals[stage] / counts[stage], 1), "samples": counts[stage]}
            for stage in sorted(counts)}

def applications_per_week(repo):
    counter = Counter()
    for app in repo.list_applications():
        if app.applied_date:
            iso = app.applied_date.isocalendar()
            counter[f"{iso.year}-W{iso.week:02d}"] += 1
    return [{"week": week, "applications": counter[week]} for week in sorted(counter)]

def resume_performance(repo):
    """Outcomes by resume version. Small samples: treat as a prompt, not proof."""
    reached = _reached_stages(repo.list_stage_events())
    groups = defaultdict(list)
    for app in repo.list_applications():
        if app.resume_version:
            groups[app.resume_version].append(
                {"reached_index": reached.get(app.id, -1), "stage": app.stage.value})
    return {key: _response_rate(rows) for key, rows in sorted(groups.items())}

def summary(repo, today):
    return {"generated_for_date": today.isoformat(), "funnel": funnel(repo),
            "response_by_role_type": response_by(repo, "role_type"),
            "response_by_location": response_by(repo, "location"),
            "time_in_stage": time_in_stage(repo, today),
            "applications_per_week": applications_per_week(repo),
            "resume_performance": resume_performance(repo),
            "note": "Calculated only from applications recorded in this tracker."}
