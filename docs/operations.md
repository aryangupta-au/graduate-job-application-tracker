# Operations

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `JOBTRACKER_DB` | `jobtracker.db` | SQLite database path |
| `JOBTRACKER_API_TOKEN` | empty | Bearer token required for API writes when set |
| `JOBTRACKER_FOLLOW_UP_DAYS` | `7` | Quiet period before a follow-up reminder |
| `JOBTRACKER_DEADLINE_DAYS` | `5` | Deadline warning window |

## Running

- CLI: `PYTHONPATH=src python3 -m jobtracker --help`
- API: `PYTHONPATH=src python3 -m jobtracker serve --port 8765`
- Docker: `docker compose up --build` (database persisted in a named volume)

## Backups and privacy

The database is a single SQLite file — copy it to back up. It contains your
job-search notes and contacts, so treat it as personal data: keep the API on
localhost or behind your own authenticated proxy, set a token before exposing
writes, and do not commit the database file (it is gitignored).
