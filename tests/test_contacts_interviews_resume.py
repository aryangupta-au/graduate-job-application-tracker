import unittest
from datetime import timedelta
from helpers import make_repo, add_job, TODAY
from jobtracker.contacts import stale_contacts, referral_coverage, contacts_by_company
from jobtracker.interviews import questions_for, categories, preparation_checklist
from jobtracker.resume_versions import assign_resume, versions_with_usage
from jobtracker.errors import DuplicateError

class TestContacts(unittest.TestCase):
    def setUp(self):
        self.repo = make_repo(); job = add_job(self.repo)
        self.app = self.repo.add_application(job.id, TODAY)
    def test_add_and_link_contact(self):
        contact = self.repo.add_contact("Alex Example", company="Example Co (synthetic)",
                                        email="alex@example.com")
        self.repo.link_contact(self.app.id, contact.id)
        self.assertEqual(len(self.repo.contacts_for_application(self.app.id)), 1)
    def test_referral_coverage(self):
        contact = self.repo.add_contact("Alex Example")
        self.repo.link_contact(self.app.id, contact.id)
        self.assertEqual(referral_coverage(self.repo)["coverage_percent"], 100.0)
    def test_stale_contacts(self):
        self.repo.add_contact("Old Contact", last_contact_date=TODAY - timedelta(days=60))
        self.repo.add_contact("Fresh Contact", last_contact_date=TODAY - timedelta(days=1))
        names = [c["name"] for c in stale_contacts(self.repo, TODAY, after_days=30)]
        self.assertIn("Old Contact", names); self.assertNotIn("Fresh Contact", names)
    def test_contacts_by_company(self):
        self.repo.add_contact("Alex Example", company="Example Co (synthetic)")
        self.assertIn("Example Co (synthetic)", contacts_by_company(self.repo))

class TestInterviews(unittest.TestCase):
    def setUp(self):
        self.repo = make_repo(); self.job = add_job(self.repo)
        self.app = self.repo.add_application(self.job.id, TODAY)
    def test_question_bank_categories(self):
        self.assertIn("cybersecurity", categories())
        self.assertTrue(all(q["category"] == "technical" for q in questions_for("technical")))
    def test_interview_note_round_trip(self):
        note = self.repo.add_interview_note(self.app.id, round_name="technical",
            scheduled_date=TODAY + timedelta(days=2), questions_asked=["API design?"],
            preparation_notes="Revise REST")
        loaded = self.repo.get_interview_note(note.id)
        self.assertEqual(loaded.questions_asked, ["API design?"])
    def test_preparation_checklist(self):
        plan = preparation_checklist(self.app, self.job, questions_for("graduate"))
        self.assertEqual(plan["company"], self.job.company); self.assertTrue(plan["checklist"])

class TestResumeVersions(unittest.TestCase):
    def setUp(self):
        self.repo = make_repo(); job = add_job(self.repo)
        self.app = self.repo.add_application(job.id, TODAY)
    def test_register_and_assign(self):
        self.repo.add_resume_version("software-v3", focus="Software")
        assign_resume(self.repo, self.app.id, "software-v3", TODAY)
        usage = versions_with_usage(self.repo)
        self.assertEqual(usage[0]["applications"], 1)
    def test_duplicate_label_rejected(self):
        self.repo.add_resume_version("software-v3")
        with self.assertRaises(DuplicateError): self.repo.add_resume_version("software-v3")
    def test_unregistered_version_still_reported(self):
        assign_resume(self.repo, self.app.id, "ad-hoc-v1", TODAY)
        labels = [v["label"] for v in versions_with_usage(self.repo)]
        self.assertIn("ad-hoc-v1", labels)

if __name__ == "__main__":
    unittest.main()
