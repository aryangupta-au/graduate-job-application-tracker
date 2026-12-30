# Architecture

The tracker is a layered Python package (`src/jobtracker`) with two thin
interfaces (CLI and REST API) and a React/TypeScript dashboard that consumes
the API. Business rules live below the interfaces so both behave identically.

## Layers

1. **Domain** — dataclasses (`JobListing`, `Application`, `Contact`,
   `ResumeVersion`, `InterviewNote`), the `Stage` enum, validation and typed
   errors with stable codes.
2. **Persistence** — SQLite schema plus a repository that owns every query.
   Stage history is stored in `stage_events`, separate from the application's
   current stage, which is what makes funnel and time-in-stage analytics exact.
3. **Services** — importer with quarantine, pipeline state machine, skill
   extraction/gap, reminders, analytics, calendar view, reporting, exporters.
4. **Interfaces** — `argparse` CLI and an `http.server` REST API. The API's
   request handling is a pure function (`handle_request`) so it is unit-tested
   without sockets; the socket layer is a small adapter.
5. **Dashboard** — React components per panel (pipeline board, analytics,
   skill gap, deadlines, interview prep) with typed API responses.

## Key decisions

- **Explicit dates.** Services receive `today` from the caller. The CLI and
  API accept an override, which keeps tests deterministic and lets users
  preview next week's reminders.
- **Quarantine, don't drop.** Invalid import rows are returned with row number,
  reason and raw content for review.
- **Frequency per advertisement.** Skill demand counts advertisements, not
  mentions, so one verbose advertisement cannot dominate the ranking.
- **Standard library only.** Zero install friction; the trade-off is a
  hand-rolled HTTP layer, acceptable for a local single-user tool.
