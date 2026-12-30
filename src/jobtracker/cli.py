import argparse, json, sys
from datetime import date
from .analytics import summary
from .calendar_view import deadline_calendar
from .config import Settings
from .dates import parse_date
from .db import connect, initialise
from .errors import TrackerError
from .exporters import applications_csv, export_json
from .importer import import_file
from .interviews import questions_for
from .pipeline import transition
from .reminders import all_reminders
from .reporting import report_html, report_json
from .repository import Repository
from .seed import seed_demo
from .skill_gap import skill_gap

def _repo(settings):
    return Repository(initialise(connect(settings.database_path)))

def _today(args):
    return parse_date(args.today) if getattr(args, "today", None) else date.today()

def _print(payload):
    print(json.dumps(payload, indent=2))

def build_parser():
    parser = argparse.ArgumentParser(prog="jobtracker",
        description="Graduate job application tracker for Australian software/IT roles.")
    parser.add_argument("--db", default=None, help="SQLite database path")
    parser.add_argument("--today", default=None, help="Override today (YYYY-MM-DD) for deterministic runs")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="Create the database schema")
    sub.add_parser("seed-demo", help="Load labelled synthetic sample data")
    p = sub.add_parser("import", help="Import job advertisements from CSV or JSON")
    p.add_argument("path")
    p = sub.add_parser("jobs", help="List job advertisements")
    p.add_argument("--role-type", default=None); p.add_argument("--location", default=None)
    p = sub.add_parser("apply", help="Save an application for a job")
    p.add_argument("job_id", type=int); p.add_argument("--deadline", default=None)
    p.add_argument("--resume-version", default="")
    p = sub.add_parser("transition", help="Move an application to a new stage")
    p.add_argument("application_id", type=int); p.add_argument("stage")
    p.add_argument("--note", default=""); p.add_argument("--resume-version", default=None)
    sub.add_parser("applications", help="List applications")
    sub.add_parser("analytics", help="Pipeline funnel and response analytics")
    p = sub.add_parser("skill-gap", help="Compare advertisement skills with your profile")
    p.add_argument("--skills", required=True, help="Comma-separated candidate skills")
    sub.add_parser("reminders", help="Deadline and follow-up reminders")
    sub.add_parser("deadlines", help="Calendar-style deadline view")
    p = sub.add_parser("questions", help="Interview question bank")
    p.add_argument("--category", default=None)
    p = sub.add_parser("report", help="Write an HTML or JSON job-search report")
    p.add_argument("--format", choices=["html", "json"], default="html")
    p.add_argument("--skills", default=""); p.add_argument("--output", default=None)
    p = sub.add_parser("export", help="Export applications as CSV or everything as JSON")
    p.add_argument("--format", choices=["csv", "json"], default="csv")
    p = sub.add_parser("serve", help="Run the REST API")
    p.add_argument("--host", default="127.0.0.1"); p.add_argument("--port", type=int, default=8765)
    return parser

def main(argv=None):
    args = build_parser().parse_args(argv)
    settings = Settings.from_env()
    if args.db:
        settings = Settings(database_path=args.db, api_token=settings.api_token)
    repo = _repo(settings)
    today = _today(args)
    try:
        if args.command == "init":
            _print({"status": "initialised", "database": settings.database_path})
        elif args.command == "seed-demo":
            _print(seed_demo(repo, today))
        elif args.command == "import":
            _print(import_file(repo, args.path).summary())
        elif args.command == "jobs":
            _print({"jobs": [j.to_dict() for j in repo.list_jobs(args.role_type, args.location)]})
        elif args.command == "apply":
            app = repo.add_application(args.job_id, today, deadline=parse_date(args.deadline),
                                       resume_version=args.resume_version)
            _print({"application": app.to_dict()})
        elif args.command == "transition":
            app = transition(repo, args.application_id, args.stage, today,
                             note=args.note, resume_version=args.resume_version)
            _print({"application": app.to_dict()})
        elif args.command == "applications":
            _print({"applications": [a.to_dict() for a in repo.list_applications()]})
        elif args.command == "analytics":
            _print(summary(repo, today))
        elif args.command == "skill-gap":
            _print(skill_gap(repo.list_jobs(), args.skills.split(",")))
        elif args.command == "reminders":
            _print(all_reminders(repo, today))
        elif args.command == "deadlines":
            _print(deadline_calendar(repo, today))
        elif args.command == "questions":
            _print({"questions": questions_for(args.category)})
        elif args.command == "report":
            skills = [s for s in args.skills.split(",") if s.strip()]
            text = report_html(repo, today, skills) if args.format == "html" else report_json(repo, today, skills)
            if args.output:
                open(args.output, "w", encoding="utf-8").write(text)
                _print({"written": args.output, "format": args.format})
            else:
                print(text)
        elif args.command == "export":
            print(applications_csv(repo) if args.format == "csv" else export_json(repo, today))
        elif args.command == "serve":
            from .api import serve
            serve(repo, host=args.host, port=args.port, expected_token=settings.api_token)
    except TrackerError as exc:
        print(json.dumps({"error": exc.code, "message": str(exc)}), file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
