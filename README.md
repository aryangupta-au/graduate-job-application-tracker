# Graduate Job Application Tracker

![Graduate Job Application Tracker](assets/banner.svg)

A local-first job-search pipeline for Australian graduate software developer,
IT support, network support and entry-level cybersecurity roles. It imports job
advertisements, tracks each application through a proper pipeline, warns about
deadlines and quiet employers, compares the skills employers ask for with your
own profile, and prepares you for interviews — with analytics calculated only
from applications you record.

> **Honest scope:** all bundled sample advertisements and contacts are
> **synthetic and labelled** (invented companies). Skill matching uses a
> curated keyword dictionary and is simplified — it counts mentions, it does
> not judge proficiency. There are no claimed success rates or employer
> statistics anywhere in this project.

![Pipeline dashboard mockup](assets/dashboard-mockup.svg)

## Features

- **Advertisement import** from CSV or JSON, with validation, duplicate
  detection and a quarantine list for bad rows (nothing is silently dropped).
- **Application pipeline** — saved → applied → screening → interview → offer,
  plus rejected and reopen — enforced by a state machine that records every
  stage change with its date and note.
- **Deadlines and follow-ups** — due-soon and overdue closing dates, plus
  polite follow-up reminders when an employer has been quiet for a set period.
- **Resume-version tracking** — record which resume version went to each role
  and see usage and outcomes per version (small samples: a prompt, not proof).
- **Skill-gap analysis** — skills extracted from advertisements with a
  transparent alias dictionary (for example Postgres → PostgreSQL), ranked by
  how many advertisements ask for them, compared with your candidate profile.
- **Contacts and referrals** — who referred you where, stale-contact warnings
  and referral coverage across your applications.
- **Interview preparation** — an original question bank across behavioural,
  technical, networking, cybersecurity, IT support, health-tech and graduate
  categories, plus per-application interview notes and checklists.
- **Analytics** — funnel conversion, response rate by role type and location,
  average time in stage, applications per week.
- **Calendar-style deadline view**, HTML/JSON reports and CSV/JSON export.
- **REST API and CLI** over the same core, with optional bearer-token
  protection for write endpoints.
- **React + TypeScript dashboard** source (pipeline board, funnel, skill gap,
  deadlines, interview prep) talking to the API.

## Architecture

![Architecture](assets/architecture.svg)

![Funnel view](assets/funnel.svg)

The Python core is layered so each concern can be tested on its own:

| Layer | Modules | Responsibility |
|---|---|---|
| Domain | `models`, `dates`, `validation`, `errors` | Dataclasses, deterministic date handling, input rules |
| Persistence | `db`, `repository` | SQLite schema and all queries |
| Import | `importer`, `quarantine` | CSV/JSON ingestion, duplicates, rejected-row review |
| Pipeline | `pipeline` | Stage state machine and stage-event history |
| Intelligence | `dictionary`, `skills`, `skill_gap` | Keyword extraction and gap ranking |
| Insight | `analytics`, `reminders`, `calendar_view`, `reporting`, `exporters` | Funnel, response rates, reminders, reports |
| People | `contacts`, `interviews`, `resume_versions` | Referrals, preparation, resume tracking |
| Interfaces | `api`, `cli`, `auth`, `seed` | REST API, command line, token check, synthetic demo data |

Dates are passed in explicitly (`--today`, `?today=`) rather than read from the
clock inside business logic, which keeps tests deterministic.

## Tech stack

- **Python 3.11+ standard library only** for the core — `sqlite3`,
  `http.server`, `argparse`, `csv`, `json`, `unittest`. No pip installs needed.
- **TypeScript + React + Vite** dashboard source in `frontend/`.
- **SQL** schema and reporting queries in `sql/` (SQLite dialect, notes for
  PostgreSQL porting included).
- **Docker** and docker-compose for the API; **GitHub Actions** CI running the
  test suite on Python 3.11 and 3.12.

## Setup

```bash
# 1. Load labelled synthetic demo data and explore
PYTHONPATH=src python3 -m jobtracker --db demo.db --today 2027-01-15 seed-demo
PYTHONPATH=src python3 -m jobtracker --db demo.db --today 2027-01-15 analytics
PYTHONPATH=src python3 -m jobtracker --db demo.db reminders
PYTHONPATH=src python3 -m jobtracker --db demo.db skill-gap \
  --skills "Python,TypeScript,React,SQL,Docker,Git,Linux,Networking"

# 2. Import your own advertisements (CSV or JSON; see data/ for the shape)
PYTHONPATH=src python3 -m jobtracker --db jobs.db import data/sample_jobs.csv
PYTHONPATH=src python3 -m jobtracker --db jobs.db import data/sample_jobs.json

# 3. Track an application through the pipeline
PYTHONPATH=src python3 -m jobtracker --db jobs.db apply 1 --resume-version software-v3
PYTHONPATH=src python3 -m jobtracker --db jobs.db transition 1 applied --resume-version software-v3
PYTHONPATH=src python3 -m jobtracker --db jobs.db transition 1 screening

# 4. Report and export
PYTHONPATH=src python3 -m jobtracker --db jobs.db report --format html --output report.html
PYTHONPATH=src python3 -m jobtracker --db jobs.db export --format csv

# 5. REST API (set JOBTRACKER_API_TOKEN to protect write endpoints)
JOBTRACKER_API_TOKEN=change-me PYTHONPATH=src python3 -m jobtracker --db jobs.db serve --port 8765
```

Dashboard (optional, needs Node.js):

```bash
cd frontend && npm install && npm run dev   # proxies /api to the Python API
```

Docker:

```bash
docker compose up --build
```

## Testing

```bash
python3 -m unittest discover -s tests -v
```

The suite covers date/validation rules, import quarantine and duplicates, the
pipeline state machine, skill extraction edge cases (JavaScript must not count
as Java), skill-gap ranking, funnel/response analytics, reminders, contacts,
interview notes, resume versions, the REST handler, token auth, reporting,
export and the CLI. Tests use fixed dates and in-memory SQLite, so they are
fast and deterministic. The frontend is TypeScript source that has not been
built in this environment (no Node toolchain run); treat `npm run build` as
the verification step on a machine with Node installed.

## Documentation

- [Architecture](docs/architecture.md) · [API reference](docs/api.md) ·
  [Data model](docs/data-model.md) · [Skill-gap method](docs/skill-gap.md) ·
  [Testing](docs/testing.md) · [Operations](docs/operations.md)

## What I learned

- Modelling a workflow as an explicit state machine (with a history table)
  makes analytics trustworthy: funnel and time-in-stage come from recorded
  events, not from guessing backwards from the current stage.
- Import pipelines need a quarantine path. Real advertisement exports contain
  broken rows; keeping them visible with reasons beats failing the whole file
  or silently dropping data.
- Keyword skill extraction is full of traps — substrings (Java in JavaScript),
  aliases (Postgres, k8s, M365) and symbols (C#, .NET, CI/CD) — and being
  transparent about the dictionary is better than pretending it is AI.
- Passing "today" through the system instead of calling the clock everywhere
  makes deadline logic trivially testable.
- A standard-library-only Python core keeps setup friction at zero while still
  supporting a real REST API, CLI, Docker image and CI.

## Limitations

- Sample advertisements are synthetic; import real advertisements yourself
  (respecting each job board's terms — there is no scraper here).
- Skill matching is keyword-based and simplified; it cannot assess depth,
  recency or transferable experience.
- Analytics describe only what you record; small numbers swing percentages.
- Single-user, local-first design: SQLite, one optional shared API token, no
  accounts, email sending or calendar sync.
- The React dashboard is source code; it needs `npm install` and a build to run.

## Licence

MIT — see [LICENSE](LICENSE).
