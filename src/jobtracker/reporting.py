import html, json
from .analytics import summary
from .reminders import all_reminders
from .skill_gap import skill_gap

def build_report(repo, today, candidate_skills=()):
    return {"analytics": summary(repo, today),
            "reminders": all_reminders(repo, today),
            "skill_gap": skill_gap(repo.list_jobs(), list(candidate_skills))}

def report_json(repo, today, candidate_skills=()):
    return json.dumps(build_report(repo, today, candidate_skills), indent=2)

def report_html(repo, today, candidate_skills=()):
    report = build_report(repo, today, candidate_skills)
    funnel = report["analytics"]["funnel"]["reached"]
    gaps = report["skill_gap"]["missing_ranked_by_demand"][:8]
    funnel_rows = "".join(
        f"<tr><td>{html.escape(stage)}</td><td>{count}</td></tr>"
        for stage, count in funnel.items())
    gap_rows = "".join(
        f"<tr><td>{html.escape(g['skill'])}</td><td>{g['advertisements']}</td>"
        f"<td>{g['share_of_ads_percent']}%</td></tr>" for g in gaps) or \
        "<tr><td colspan='3'>No gaps in the analysed advertisements.</td></tr>"
    deadlines = report["reminders"]["deadlines"]
    deadline_items = "".join(
        f"<li>{html.escape(d['company'])} — {html.escape(d['title'])}: "
        f"{html.escape(d['deadline'])} ({d['days_remaining']} days)</li>"
        for d in deadlines) or "<li>No deadlines due soon.</li>"
    return f"""<!DOCTYPE html>
<html lang="en-AU"><head><meta charset="utf-8">
<title>Job Search Report — {today.isoformat()}</title>
<style>body{{font-family:system-ui,sans-serif;margin:2rem;color:#17202a}}
table{{border-collapse:collapse;margin:1rem 0}}td,th{{border:1px solid #ccd;padding:.4rem .8rem}}
.note{{color:#555}}</style></head><body>
<h1>Job Search Report</h1>
<p class="note">Generated for {today.isoformat()} from applications recorded in this
tracker only. Sample advertisements are synthetic; skill matching uses a curated
keyword dictionary and is simplified.</p>
<h2>Pipeline funnel (stage reached)</h2>
<table><tr><th>Stage</th><th>Applications</th></tr>{funnel_rows}</table>
<h2>Top skill gaps</h2>
<table><tr><th>Skill</th><th>Advertisements</th><th>Share</th></tr>{gap_rows}</table>
<h2>Deadlines due soon</h2><ul>{deadline_items}</ul>
</body></html>"""
