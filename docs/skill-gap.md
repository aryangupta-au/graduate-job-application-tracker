# Skill-gap method

Skill extraction uses a curated dictionary (`src/jobtracker/dictionary.py`)
mapping canonical skills to aliases — for example PostgreSQL ← postgres,
Kubernetes ← k8s, Microsoft 365 ← M365, IT Support ← service desk / help desk.

Matching rules:

- Case-insensitive, with boundaries that handle symbols (`C#`, `.NET`,
  `CI/CD`, `Node.js`) and avoid substring traps (JavaScript does not count as
  Java; "going" does not count as Go — only `golang` matches Go).
- Demand is counted **per advertisement**, then ranked. The report shows each
  skill's share of analysed advertisements.
- Coverage is the share of distinct requested skills present in the candidate
  profile. Profile skills are normalised through the same alias table.

Honest limits: this is keyword matching. It cannot tell whether a mention is
essential or "nice to have", how deep your experience is, or whether a skill
was implied without being named. Treat the ranking as a study-planning prompt
and always read the actual advertisement.
