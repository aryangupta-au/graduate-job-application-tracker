# Data model

See `sql/schema.sql` for the full DDL.

- **jobs** — advertisements. Unique on `(company, title, url)` for duplicate
  detection. `synthetic` flags demonstration data so it can never be mistaken
  for real advertisements.
- **applications** — one row per tracked application: current stage, applied
  date, deadline, resume/cover-letter versions, notes, last contact.
- **stage_events** — append-only history of every stage change. Funnel
  conversion, response rate and time-in-stage are derived from this table.
- **resume_versions** — registered resume variants (label, focus, file name).
  Applications may reference unregistered labels; reporting still shows them.
- **contacts** and **application_contacts** — referral network, linked to the
  applications they helped with.
- **interview_notes** — round, date, interviewers, questions asked,
  preparation notes and outcome per application.

Dates are stored as ISO `YYYY-MM-DD` text, which sorts correctly and ports
cleanly to PostgreSQL `DATE` columns.
