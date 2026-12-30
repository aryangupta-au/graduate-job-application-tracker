-- Graduate Job Application Tracker schema (SQLite dialect; portable to PostgreSQL
-- with SERIAL/IDENTITY and TIMESTAMP adjustments). Mirrors src/jobtracker/db.py.
CREATE TABLE jobs (
  id INTEGER PRIMARY KEY, title TEXT NOT NULL, company TEXT NOT NULL,
  location TEXT NOT NULL DEFAULT 'Australia', role_type TEXT NOT NULL DEFAULT 'other',
  description TEXT NOT NULL DEFAULT '', url TEXT NOT NULL DEFAULT '',
  source TEXT NOT NULL DEFAULT 'manual', salary_min INTEGER, salary_max INTEGER,
  closing_date TEXT, synthetic INTEGER NOT NULL DEFAULT 0,
  UNIQUE(company, title, url));
CREATE TABLE resume_versions (
  id INTEGER PRIMARY KEY, label TEXT NOT NULL UNIQUE, focus TEXT NOT NULL DEFAULT '',
  file_name TEXT NOT NULL DEFAULT '', created_date TEXT, notes TEXT NOT NULL DEFAULT '');
CREATE TABLE applications (
  id INTEGER PRIMARY KEY, job_id INTEGER NOT NULL REFERENCES jobs(id),
  stage TEXT NOT NULL DEFAULT 'saved', applied_date TEXT, deadline TEXT,
  resume_version TEXT NOT NULL DEFAULT '', cover_letter_version TEXT NOT NULL DEFAULT '',
  notes TEXT NOT NULL DEFAULT '', last_contact_date TEXT,
  created_date TEXT, updated_date TEXT);
CREATE TABLE stage_events (
  id INTEGER PRIMARY KEY, application_id INTEGER NOT NULL REFERENCES applications(id),
  from_stage TEXT, to_stage TEXT NOT NULL, event_date TEXT NOT NULL, note TEXT NOT NULL DEFAULT '');
CREATE TABLE contacts (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, company TEXT NOT NULL DEFAULT '',
  role TEXT NOT NULL DEFAULT '', email TEXT NOT NULL DEFAULT '',
  relationship TEXT NOT NULL DEFAULT 'referral', notes TEXT NOT NULL DEFAULT '',
  last_contact_date TEXT);
CREATE TABLE application_contacts (
  application_id INTEGER NOT NULL, contact_id INTEGER NOT NULL,
  PRIMARY KEY(application_id, contact_id));
CREATE TABLE interview_notes (
  id INTEGER PRIMARY KEY, application_id INTEGER NOT NULL REFERENCES applications(id),
  round_name TEXT NOT NULL DEFAULT 'interview', scheduled_date TEXT,
  interviewers TEXT NOT NULL DEFAULT '', questions_asked TEXT NOT NULL DEFAULT '[]',
  preparation_notes TEXT NOT NULL DEFAULT '', outcome TEXT NOT NULL DEFAULT '');
CREATE INDEX idx_applications_stage ON applications(stage);
CREATE INDEX idx_events_application ON stage_events(application_id);
