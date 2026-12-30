from .skills import skill_frequency, normalise_profile_skills, job_skills

def skill_gap(jobs, candidate_skills):
    """Compare skills asked for in advertisements with the candidate profile.

    Frequency is per advertisement, not per mention, so one long advertisement
    cannot dominate the ranking.
    """
    have = normalise_profile_skills(candidate_skills)
    frequency = skill_frequency(jobs)
    total_ads = len(jobs)
    matched, missing = [], []
    for row in frequency:
        entry = {**row, "share_of_ads_percent": round(100 * row["advertisements"] / total_ads, 1) if total_ads else 0.0}
        (matched if row["skill"] in have else missing).append(entry)
    distinct = len(frequency)
    return {
        "advertisements_analysed": total_ads,
        "distinct_skills_requested": distinct,
        "candidate_skills_recognised": sorted(have),
        "coverage_percent": round(100 * len(matched) / distinct, 1) if distinct else 0.0,
        "matched": matched,
        "missing_ranked_by_demand": missing,
        "top_gap": missing[0]["skill"] if missing else None,
        "method": "Curated keyword dictionary; simplified matching, not a judgement of proficiency.",
    }

def jobs_matching_profile(jobs, candidate_skills, minimum_overlap=1):
    have = normalise_profile_skills(candidate_skills)
    scored = []
    for job in jobs:
        overlap = sorted(job_skills(job) & have)
        if len(overlap) >= minimum_overlap:
            scored.append({"job_id": job.id, "title": job.title, "company": job.company,
                           "matching_skills": overlap, "match_count": len(overlap)})
    return sorted(scored, key=lambda r: (-r["match_count"], r["company"], r["title"]))
