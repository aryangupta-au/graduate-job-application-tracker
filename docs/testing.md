# Testing

```bash
python3 -m unittest discover -s tests -v
```

- Standard-library `unittest` only; no pip installs.
- In-memory SQLite per test class; fixed "today" (15 January 2027) for all
  date-sensitive logic.
- Coverage areas: dates and validation, repository behaviour, CSV/JSON import
  with quarantine and duplicates, pipeline transitions (including illegal
  skips, terminal offer and reopen), skill extraction edge cases, skill-gap
  ranking, funnel/response/time-in-stage analytics, reminders and calendar,
  contacts/referrals, interview notes and question bank, resume versions,
  REST handler and token auth, HTML/JSON reporting, CSV/JSON export, seed
  data labelling and the CLI end to end.
- The TypeScript dashboard is not compiled by the Python suite; run
  `npm install && npm run build` in `frontend/` to type-check and build it.
- CI (`.github/workflows/ci.yml`) runs the suite on Python 3.11 and 3.12.
