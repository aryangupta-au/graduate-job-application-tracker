"""REST API on the Python standard library http.server.

Read endpoints are open for local use; write endpoints require a bearer token
when JOBTRACKER_API_TOKEN is configured. See docs/api.md.
"""
import json
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from .analytics import summary
from .auth import bearer_token, require_token
from .calendar_view import deadline_calendar
from .dates import parse_date
from .errors import TrackerError, ValidationError, NotFoundError
from .interviews import questions_for, categories
from .pipeline import transition, next_stages
from .reminders import all_reminders
from .skill_gap import skill_gap

def _today(query):
    values = query.get("today") or []
    return parse_date(values[0]) if values else date.today()

def handle_request(repo, method, raw_path, body=None, token="", expected_token=""):
    """Pure request handler: returns (status, payload). Easy to unit test."""
    parsed = urlparse(raw_path)
    path = parsed.path.rstrip("/") or "/"
    query = parse_qs(parsed.query)
    body = body or {}
    try:
        if method == "GET" and path in {"/", "/health"}:
            return 200, {"status": "ok", "service": "graduate-job-application-tracker"}
        if method == "GET" and path == "/jobs":
            jobs = repo.list_jobs(role_type=(query.get("role_type") or [None])[0],
                                  location=(query.get("location") or [None])[0])
            return 200, {"jobs": [j.to_dict() for j in jobs]}
        if method == "POST" and path == "/jobs":
            require_token(token, expected_token)
            return 201, {"job": repo.add_job(body).to_dict()}
        if method == "GET" and path == "/applications":
            apps = repo.list_applications(stage=(query.get("stage") or [None])[0])
            return 200, {"applications": [{**a.to_dict(), "next_stages": next_stages(a.stage)}
                                           for a in apps]}
        if method == "POST" and path == "/applications":
            require_token(token, expected_token)
            if "job_id" not in body:
                raise ValidationError("job_id is required")
            app = repo.add_application(int(body["job_id"]), _today(query),
                deadline=parse_date(body.get("deadline")),
                resume_version=str(body.get("resume_version") or ""),
                notes=str(body.get("notes") or ""))
            return 201, {"application": app.to_dict()}
        if method == "POST" and path.startswith("/applications/") and path.endswith("/transition"):
            require_token(token, expected_token)
            app_id = int(path.split("/")[2])
            if "stage" not in body:
                raise ValidationError("stage is required")
            app = transition(repo, app_id, body["stage"], _today(query),
                             note=str(body.get("note") or ""),
                             resume_version=body.get("resume_version"))
            return 200, {"application": app.to_dict()}
        if method == "GET" and path == "/analytics":
            return 200, summary(repo, _today(query))
        if method == "GET" and path == "/skill-gap":
            skills = (query.get("skills") or [""])[0].split(",")
            return 200, skill_gap(repo.list_jobs(), [s for s in skills if s.strip()])
        if method == "GET" and path == "/reminders":
            return 200, all_reminders(repo, _today(query))
        if method == "GET" and path == "/deadlines":
            return 200, deadline_calendar(repo, _today(query))
        if method == "GET" and path == "/contacts":
            return 200, {"contacts": [c.to_dict() for c in repo.list_contacts()]}
        if method == "POST" and path == "/contacts":
            require_token(token, expected_token)
            contact = repo.add_contact(body.get("name", ""), company=body.get("company", ""),
                role=body.get("role", ""), email=body.get("email", ""),
                relationship=body.get("relationship", "referral"), notes=body.get("notes", ""))
            return 201, {"contact": contact.to_dict()}
        if method == "GET" and path == "/interview-questions":
            category = (query.get("category") or [None])[0]
            return 200, {"categories": categories(), "questions": questions_for(category)}
        if method == "GET" and path == "/resume-versions":
            from .resume_versions import versions_with_usage
            return 200, {"resume_versions": versions_with_usage(repo)}
        raise NotFoundError(f"No route for {method} {path}")
    except TrackerError as exc:
        status = {"not_found": 404, "authentication_error": 401, "duplicate": 409}.get(exc.code, 400)
        return status, {"error": exc.code, "message": str(exc)}
    except (ValueError, TypeError) as exc:
        return 400, {"error": "validation_error", "message": str(exc)}

def make_handler(repo, expected_token=""):
    class Handler(BaseHTTPRequestHandler):
        def _dispatch(self, method):
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length) if length else b""
            try:
                body = json.loads(raw.decode("utf-8")) if raw else {}
            except json.JSONDecodeError:
                body = {}
            status, payload = handle_request(
                repo, method, self.path, body,
                token=bearer_token(self.headers.get("Authorization", "")),
                expected_token=expected_token)
            data = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        def do_GET(self):
            self._dispatch("GET")
        def do_POST(self):
            self._dispatch("POST")
        def log_message(self, *args):
            pass
    return Handler

def serve(repo, host="127.0.0.1", port=8765, expected_token=""):
    server = ThreadingHTTPServer((host, port), make_handler(repo, expected_token))
    print(f"Job tracker API listening on http://{host}:{port}")
    server.serve_forever()
