"""Resume-version tracking helpers."""

def assign_resume(repo, application_id, label, today):
    app = repo.get_application(application_id)
    app.resume_version = label
    app.updated_date = today
    return repo.update_application(app)

def versions_with_usage(repo):
    usage = {row["resume_version"]: row["applications"] for row in repo.resume_usage()}
    versions = []
    for version in repo.list_resume_versions():
        versions.append({**version.to_dict(), "applications": usage.get(version.label, 0)})
    known = {v["label"] for v in versions}
    for label, count in usage.items():
        if label not in known:
            versions.append({"label": label, "focus": "", "file_name": "",
                             "created_date": None, "notes": "Used but not registered.",
                             "applications": count})
    return versions
