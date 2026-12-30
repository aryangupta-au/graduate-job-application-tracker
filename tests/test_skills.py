import unittest
from helpers import make_repo, add_job
from jobtracker.skills import extract_skills, skill_frequency
from jobtracker.skill_gap import skill_gap, jobs_matching_profile
from jobtracker.dictionary import canonical_skill

class TestSkills(unittest.TestCase):
    def test_extract_basic(self):
        self.assertIn("Python", extract_skills("We use Python and React daily"))
    def test_alias_postgres(self):
        self.assertIn("PostgreSQL", extract_skills("Experience with Postgres required"))
    def test_csharp(self):
        self.assertIn("C#", extract_skills("C# and .NET development"))
    def test_no_false_positive_substring(self):
        # "javascript" must not also count as Java.
        skills = extract_skills("JavaScript frontend role")
        self.assertIn("JavaScript", skills); self.assertNotIn("Java", skills)
    def test_go_not_matched_in_going(self):
        self.assertNotIn("Go", extract_skills("Going to production with golang services") - {"Go"} | set())
        self.assertIn("Go", extract_skills("golang services"))
    def test_canonical_alias(self):
        self.assertEqual(canonical_skill("postgres"), "PostgreSQL")
        self.assertEqual(canonical_skill("python"), "Python")

class TestSkillGap(unittest.TestCase):
    def setUp(self):
        self.repo = make_repo()
        add_job(self.repo, description="Python React PostgreSQL Docker")
        add_job(self.repo, title="IT Support", company="Other (synthetic)", role_type="it-support",
                description="Microsoft 365 Active Directory Linux Python")
        self.jobs = self.repo.list_jobs()
    def test_frequency_counts_ads_not_mentions(self):
        freq = {r["skill"]: r["advertisements"] for r in skill_frequency(self.jobs)}
        self.assertEqual(freq["Python"], 2)
    def test_gap_ranked_by_demand(self):
        gap = skill_gap(self.jobs, ["Python"])
        self.assertEqual(gap["missing_ranked_by_demand"][0]["advertisements"], 1)
        self.assertNotIn("Python", [r["skill"] for r in gap["missing_ranked_by_demand"]])
    def test_coverage_percent(self):
        gap = skill_gap(self.jobs, ["Python", "React", "PostgreSQL", "Docker",
                                    "Microsoft 365", "Active Directory", "Linux", "IT Support"])
        self.assertEqual(gap["coverage_percent"], 100.0)
    def test_empty_ads(self):
        gap = skill_gap([], ["Python"])
        self.assertEqual(gap["advertisements_analysed"], 0); self.assertIsNone(gap["top_gap"])
    def test_jobs_matching_profile(self):
        matches = jobs_matching_profile(self.jobs, ["Python", "React"], minimum_overlap=2)
        self.assertEqual(len(matches), 1); self.assertEqual(matches[0]["match_count"], 2)
    def test_method_disclosed(self):
        self.assertIn("simplified", skill_gap(self.jobs, [])["method"])

if __name__ == "__main__":
    unittest.main()
