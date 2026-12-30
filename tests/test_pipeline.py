import unittest
from datetime import timedelta
from helpers import make_repo, add_job, TODAY
from jobtracker.pipeline import transition, can_transition, next_stages
from jobtracker.errors import InvalidTransitionError

class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.repo = make_repo(); self.job = add_job(self.repo)
        self.app = self.repo.add_application(self.job.id, TODAY, resume_version="software-v3")
    def test_starts_saved(self): self.assertEqual(self.app.stage.value, "saved")
    def test_happy_path(self):
        day = TODAY
        for stage in ["applied", "screening", "interview", "offer"]:
            day += timedelta(days=2)
            app = transition(self.repo, self.app.id, stage, day)
        self.assertEqual(app.stage.value, "offer")
    def test_applied_date_recorded(self):
        app = transition(self.repo, self.app.id, "applied", TODAY + timedelta(days=1))
        self.assertEqual(app.applied_date, TODAY + timedelta(days=1))
    def test_cannot_skip_stages(self):
        with self.assertRaises(InvalidTransitionError):
            transition(self.repo, self.app.id, "interview", TODAY)
    def test_same_stage_rejected(self):
        with self.assertRaises(InvalidTransitionError):
            transition(self.repo, self.app.id, "saved", TODAY)
    def test_reject_from_applied(self):
        transition(self.repo, self.app.id, "applied", TODAY)
        app = transition(self.repo, self.app.id, "rejected", TODAY + timedelta(days=3))
        self.assertEqual(app.stage.value, "rejected")
    def test_rejected_can_reopen(self):
        transition(self.repo, self.app.id, "rejected", TODAY)
        app = transition(self.repo, self.app.id, "saved", TODAY + timedelta(days=1))
        self.assertEqual(app.stage.value, "saved")
    def test_offer_is_terminal(self):
        day = TODAY
        for stage in ["applied", "screening", "interview", "offer"]:
            day += timedelta(days=1); transition(self.repo, self.app.id, stage, day)
        with self.assertRaises(InvalidTransitionError):
            transition(self.repo, self.app.id, "rejected", day)
    def test_events_recorded(self):
        transition(self.repo, self.app.id, "applied", TODAY)
        events = self.repo.list_stage_events(self.app.id)
        self.assertEqual([e.to_stage for e in events], ["saved", "applied"])
    def test_resume_version_updated_on_transition(self):
        app = transition(self.repo, self.app.id, "applied", TODAY, resume_version="software-v4")
        self.assertEqual(app.resume_version, "software-v4")
    def test_can_transition_helper(self):
        self.assertTrue(can_transition("saved", "applied"))
        self.assertFalse(can_transition("saved", "offer"))
    def test_next_stages(self):
        self.assertEqual(next_stages("applied"), ["rejected", "screening"])

if __name__ == "__main__":
    unittest.main()
