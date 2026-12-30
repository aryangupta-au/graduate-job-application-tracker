import re
from collections import Counter
from .dictionary import SKILL_ALIASES, canonical_skill

def _pattern(alias):
    # Word-ish boundaries that still allow c#, .net, ci/cd and node.js.
    return re.compile(r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])", re.IGNORECASE)

_PATTERNS = {skill: [_pattern(a) for a in aliases] for skill, aliases in SKILL_ALIASES.items()}

def extract_skills(text):
    """Return the set of canonical skills mentioned in advertisement text."""
    found = set()
    haystack = str(text or "")
    for skill, patterns in _PATTERNS.items():
        if any(p.search(haystack) for p in patterns):
            found.add(skill)
    return found

def job_skills(job):
    return extract_skills(f"{job.title} {job.description}")

def skill_frequency(jobs):
    """How many advertisements mention each skill, most frequent first."""
    counter = Counter()
    for job in jobs:
        counter.update(job_skills(job))
    return [{"skill": skill, "advertisements": count}
            for skill, count in counter.most_common()]

def normalise_profile_skills(skills):
    return {canonical_skill(s) for s in skills if str(s).strip()}
