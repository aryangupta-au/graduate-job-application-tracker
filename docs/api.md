# API reference

Base URL when running locally: `http://127.0.0.1:8765`

Read endpoints are open for local use. Write endpoints require
`Authorization: Bearer <token>` when `JOBTRACKER_API_TOKEN` is set.

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Service status |
| GET | `/jobs?role_type=&location=` | List advertisements |
| POST | `/jobs` | Create an advertisement (token) |
| GET | `/applications?stage=` | List applications with allowed next stages |
| POST | `/applications` | Save an application: `{job_id, deadline, resume_version}` (token) |
| POST | `/applications/{id}/transition` | Move stage: `{stage, note, resume_version}` (token) |
| GET | `/analytics?today=YYYY-MM-DD` | Funnel, response rates, time in stage |
| GET | `/skill-gap?skills=Python,React` | Skill-gap analysis for a profile |
| GET | `/reminders?today=` | Deadline and follow-up reminders |
| GET | `/deadlines?today=` | Calendar-style deadline grouping |
| GET | `/contacts` | List contacts/referrals |
| POST | `/contacts` | Create a contact (token) |
| GET | `/interview-questions?category=` | Question bank |
| GET | `/resume-versions` | Resume versions with usage counts |

Errors return JSON: `{"error": "<code>", "message": "<detail>"}` with status
400 (validation / invalid transition), 401 (token), 404 (not found) or
409 (duplicate).
