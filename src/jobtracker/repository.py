import json
from .dates import parse_date, format_date
from .errors import NotFoundError, DuplicateError
from .models import JobListing, Application, Stage, StageEvent, Contact, ResumeVersion, InterviewNote
from .validation import validate_job_row, validate_email, require_text

class Repository:
    def __init__(self, conn):
        self.conn = conn

    # --- jobs ---------------------------------------------------------
    def add_job(self, row):
        data = validate_job_row(row)
        try:
            cur = self.conn.execute(
                """INSERT INTO jobs(title,company,location,role_type,description,url,source,
                   salary_min,salary_max,closing_date,synthetic) VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (data["title"], data["company"], data["location"], data["role_type"],
                 data["description"], data["url"], data["source"], data["salary_min"],
                 data["salary_max"], format_date(data["closing_date"]), int(data["synthetic"])))
        except Exception as exc:
            if "UNIQUE" in str(exc):
                raise DuplicateError(f"Duplicate job: {data['company']} / {data['title']}") from exc
            raise
        self.conn.commit()
        return self.get_job(cur.lastrowid)

    def get_job(self, job_id):
        row = self.conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        if row is None:
            raise NotFoundError(f"Job {job_id} not found")
        return self._job(row)

    def list_jobs(self, role_type=None, location=None):
        sql, params = "SELECT * FROM jobs WHERE 1=1", []
        if role_type:
            sql += " AND role_type=?"; params.append(role_type)
        if location:
            sql += " AND location LIKE ?"; params.append(f"%{location}%")
        sql += " ORDER BY closing_date IS NULL, closing_date, company, title"
        return [self._job(r) for r in self.conn.execute(sql, params)]

    @staticmethod
    def _job(row):
        return JobListing(id=row["id"], title=row["title"], company=row["company"],
            location=row["location"], role_type=row["role_type"], description=row["description"],
            url=row["url"], source=row["source"], salary_min=row["salary_min"],
            salary_max=row["salary_max"], closing_date=parse_date(row["closing_date"]),
            synthetic=bool(row["synthetic"]))

    # --- applications -------------------------------------------------
    def add_application(self, job_id, today, deadline=None, resume_version="", notes=""):
        self.get_job(job_id)
        cur = self.conn.execute(
            """INSERT INTO applications(job_id,stage,deadline,resume_version,notes,created_date,updated_date)
               VALUES (?,?,?,?,?,?,?)""",
            (job_id, Stage.SAVED.value, format_date(deadline), resume_version, notes,
             format_date(today), format_date(today)))
        app_id = cur.lastrowid
        self.conn.execute(
            "INSERT INTO stage_events(application_id,from_stage,to_stage,event_date,note) VALUES (?,?,?,?,?)",
            (app_id, None, Stage.SAVED.value, format_date(today), "Application saved"))
        self.conn.commit()
        return self.get_application(app_id)

    def get_application(self, app_id):
        row = self.conn.execute("SELECT * FROM applications WHERE id=?", (app_id,)).fetchone()
        if row is None:
            raise NotFoundError(f"Application {app_id} not found")
        return self._application(row)

    def list_applications(self, stage=None):
        sql, params = "SELECT * FROM applications WHERE 1=1", []
        if stage:
            sql += " AND stage=?"; params.append(Stage(stage).value)
        sql += " ORDER BY deadline IS NULL, deadline, id"
        return [self._application(r) for r in self.conn.execute(sql, params)]

    def update_application(self, app):
        self.conn.execute(
            """UPDATE applications SET stage=?,applied_date=?,deadline=?,resume_version=?,
               cover_letter_version=?,notes=?,last_contact_date=?,updated_date=? WHERE id=?""",
            (app.stage.value, format_date(app.applied_date), format_date(app.deadline),
             app.resume_version, app.cover_letter_version, app.notes,
             format_date(app.last_contact_date), format_date(app.updated_date), app.id))
        self.conn.commit()
        return self.get_application(app.id)

    @staticmethod
    def _application(row):
        return Application(id=row["id"], job_id=row["job_id"], stage=Stage(row["stage"]),
            applied_date=parse_date(row["applied_date"]), deadline=parse_date(row["deadline"]),
            resume_version=row["resume_version"], cover_letter_version=row["cover_letter_version"],
            notes=row["notes"], last_contact_date=parse_date(row["last_contact_date"]),
            created_date=parse_date(row["created_date"]), updated_date=parse_date(row["updated_date"]))

    def add_stage_event(self, application_id, from_stage, to_stage, event_date, note=""):
        cur = self.conn.execute(
            "INSERT INTO stage_events(application_id,from_stage,to_stage,event_date,note) VALUES (?,?,?,?,?)",
            (application_id, from_stage, to_stage, format_date(event_date), note))
        self.conn.commit()
        return cur.lastrowid

    def list_stage_events(self, application_id=None):
        sql, params = "SELECT * FROM stage_events WHERE 1=1", []
        if application_id is not None:
            sql += " AND application_id=?"; params.append(application_id)
        sql += " ORDER BY event_date, id"
        return [StageEvent(id=r["id"], application_id=r["application_id"],
                from_stage=r["from_stage"], to_stage=r["to_stage"],
                event_date=parse_date(r["event_date"]), note=r["note"])
                for r in self.conn.execute(sql, params)]

    # --- resume versions, contacts, interviews -----------------------
    def add_resume_version(self, label, focus="", file_name="", created_date=None, notes=""):
        label = require_text(label, "label")
        try:
            cur = self.conn.execute(
                "INSERT INTO resume_versions(label,focus,file_name,created_date,notes) VALUES (?,?,?,?,?)",
                (label, focus, file_name, format_date(created_date), notes))
        except Exception as exc:
            if "UNIQUE" in str(exc):
                raise DuplicateError(f"Resume version already exists: {label}") from exc
            raise
        self.conn.commit()
        return ResumeVersion(id=cur.lastrowid, label=label, focus=focus, file_name=file_name,
                             created_date=created_date, notes=notes)

    def list_resume_versions(self):
        return [ResumeVersion(id=r["id"], label=r["label"], focus=r["focus"],
                file_name=r["file_name"], created_date=parse_date(r["created_date"]), notes=r["notes"])
                for r in self.conn.execute("SELECT * FROM resume_versions ORDER BY label")]

    def resume_usage(self):
        rows = self.conn.execute(
            """SELECT resume_version, COUNT(*) AS n FROM applications
               WHERE resume_version <> '' GROUP BY resume_version ORDER BY n DESC, resume_version""")
        return [{"resume_version": r["resume_version"], "applications": r["n"]} for r in rows]

    def add_contact(self, name, company="", role="", email="", relationship="referral",
                    notes="", last_contact_date=None):
        cur = self.conn.execute(
            """INSERT INTO contacts(name,company,role,email,relationship,notes,last_contact_date)
               VALUES (?,?,?,?,?,?,?)""",
            (require_text(name, "name"), company, role, validate_email(email), relationship,
             notes, format_date(last_contact_date)))
        self.conn.commit()
        return self.get_contact(cur.lastrowid)

    def get_contact(self, contact_id):
        row = self.conn.execute("SELECT * FROM contacts WHERE id=?", (contact_id,)).fetchone()
        if row is None:
            raise NotFoundError(f"Contact {contact_id} not found")
        return Contact(id=row["id"], name=row["name"], company=row["company"], role=row["role"],
            email=row["email"], relationship=row["relationship"], notes=row["notes"],
            last_contact_date=parse_date(row["last_contact_date"]))

    def list_contacts(self, company=None):
        sql, params = "SELECT * FROM contacts WHERE 1=1", []
        if company:
            sql += " AND company LIKE ?"; params.append(f"%{company}%")
        sql += " ORDER BY company, name"
        return [self.get_contact(r["id"]) for r in self.conn.execute(sql, params)]

    def link_contact(self, application_id, contact_id):
        self.get_application(application_id); self.get_contact(contact_id)
        self.conn.execute("INSERT OR IGNORE INTO application_contacts VALUES (?,?)",
                          (application_id, contact_id))
        self.conn.commit()

    def contacts_for_application(self, application_id):
        rows = self.conn.execute(
            "SELECT contact_id FROM application_contacts WHERE application_id=? ORDER BY contact_id",
            (application_id,))
        return [self.get_contact(r["contact_id"]) for r in rows]

    def add_interview_note(self, application_id, round_name="interview", scheduled_date=None,
                           interviewers="", questions_asked=None, preparation_notes="", outcome=""):
        self.get_application(application_id)
        cur = self.conn.execute(
            """INSERT INTO interview_notes(application_id,round_name,scheduled_date,interviewers,
               questions_asked,preparation_notes,outcome) VALUES (?,?,?,?,?,?,?)""",
            (application_id, round_name, format_date(scheduled_date), interviewers,
             json.dumps(list(questions_asked or [])), preparation_notes, outcome))
        self.conn.commit()
        return self.get_interview_note(cur.lastrowid)

    def get_interview_note(self, note_id):
        row = self.conn.execute("SELECT * FROM interview_notes WHERE id=?", (note_id,)).fetchone()
        if row is None:
            raise NotFoundError(f"Interview note {note_id} not found")
        return InterviewNote(id=row["id"], application_id=row["application_id"],
            round_name=row["round_name"], scheduled_date=parse_date(row["scheduled_date"]),
            interviewers=row["interviewers"], questions_asked=json.loads(row["questions_asked"]),
            preparation_notes=row["preparation_notes"], outcome=row["outcome"])

    def list_interview_notes(self, application_id=None):
        sql, params = "SELECT id FROM interview_notes WHERE 1=1", []
        if application_id is not None:
            sql += " AND application_id=?"; params.append(application_id)
        sql += " ORDER BY scheduled_date IS NULL, scheduled_date, id"
        return [self.get_interview_note(r["id"]) for r in self.conn.execute(sql, params)]
