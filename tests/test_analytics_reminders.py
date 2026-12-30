import unittest
from datetime import timedelta
from helpers import make_repo, add_job, TODAY
from jobtracker.pipeline import transition
from jobtracker.analytics import funnel, response_by, time_in_stage, applications_per_week, summary
from jobtracker.reminders import deadline_reminders, follow_up_reminders
from jobtracker.calendar_view import deadline_calendar

def build(repo):
    job1 = add_job(repo)
    job2 = add_job(repo, title="IT Support Officer", company="Council (synthetic)", role_type="it-support")
    job3 = add_job(repo, title="Cyber Analyst", company="Sec (synthetic)", role_type="cybersecurity",
                   location="Sydney NSW")
    a1 = repo.add_application(job1.id, TODAY - timedelta(days=14), deadline=TODAY + timedelta(days=2))
    transition(repo, a1.id, "applied", TODAY - timedelta(days=13), resume_version="software-v3")
    transition(repo, a1.id, "screening", TODAY - timedelta(days=7))
    transition(repo, a1.id, "interview", TODAY - timedelta(days=2))
    a2 = repo.add_application(job2.id, TODAY - timedelta(days=10), deadline=TODAY + timedelta(days=20))
    transition(repo, a2.id, "applied", TODAY - timedelta(days=9), resume_version="it-support-v1")
    a3 = repo.add_application(job3.id, TODAY - timedelta(days=3), deadline=TODAY - timedelta(days=1))
    return a1, a2, a3

class TestAnalytics(unittest.TestCase):
    def setUp(self): self.repo = make_repo(); build(self.repo)
    def test_funnel_reached_counts(self):
        reached = funnel(self.repo)["reached"]
        self.assertEqual(reached["saved"], 3); self.assertEqual(reached["applied"], 2)
        self.assertEqual(reached["interview"], 1); self.assertEqual(reached["offer"], 0)
    def test_funnel_conversion(self):
        conv = funnel(self.repo)["conversion_percent"]
        self.assertEqual(conv["applied_to_screening_percent"], 50.0)
    def test_response_by_role(self):
        by_role = response_by(self.repo, "role_type")
        self.assertEqual(by_role["software-developer"]["response_rate_percent"], 100.0)
        self.assertEqual(by_role["it-support"]["response_rate_percent"], 0.0)
    def test_response_by_location(self):
        by_loc = response_by(self.repo, "location")
        self.assertIn("Melbourne VIC", by_loc)
    def test_time_in_stage(self):
        stages = time_in_stage(self.repo, TODAY)
        self.assertIn("applied", stages); self.assertGreater(stages["applied"]["average_days"], 0)
    def test_applications_per_week(self):
        weeks = applications_per_week(self.repo)
        self.assertEqual(sum(w["applications"] for w in weeks), 2)
    def test_summary_note(self):
        self.assertIn("recorded in this tracker", summary(self.repo, TODAY)["note"])

class TestReminders(unittest.TestCase):
    def setUp(self): self.repo = make_repo(); build(self.repo)
    def test_deadline_due_soon_and_overdue(self):
        reminders = deadline_reminders(self.repo, TODAY, warning_days=5)
        statuses = {r["status"] for r in reminders}
        self.assertIn("overdue", statuses); self.assertIn("due-soon", statuses)
    def test_follow_up_after_quiet_period(self):
        follow = follow_up_reminders(self.repo, TODAY, after_days=7)
        companies = [r["company"] for r in follow]
        self.assertIn("Council (synthetic)", companies)
    def test_calendar_groups_by_date(self):
        cal = deadline_calendar(self.repo, TODAY, horizon_days=30)
        self.assertTrue(cal["by_date"]); self.assertTrue(cal["by_month"])

if __name__ == "__main__":
    unittest.main()
