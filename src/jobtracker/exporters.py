import csv, io, json

def applications_csv(repo):
    jobs = {j.id: j for j in repo.list_jobs()}
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["application_id", "company", "title", "location", "role_type", "stage",
                     "applied_date", "deadline", "resume_version"])
    for app in repo.list_applications():
        job = jobs.get(app.job_id)
        writer.writerow([app.id, job.company if job else "", job.title if job else "",
                         job.location if job else "", job.role_type if job else "",
                         app.stage.value, app.applied_date or "", app.deadline or "",
                         app.resume_version])
    return buffer.getvalue()

def export_json(repo, today):
    from .analytics import summary
    return json.dumps({
        "exported_for_date": today.isoformat(),
        "jobs": [j.to_dict() for j in repo.list_jobs()],
        "applications": [a.to_dict() for a in repo.list_applications()],
        "contacts": [c.to_dict() for c in repo.list_contacts()],
        "analytics": summary(repo, today),
    }, indent=2)
