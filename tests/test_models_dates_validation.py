import unittest
from datetime import date
from helpers import make_repo, add_job, TODAY
from jobtracker.dates import parse_date, days_until, is_overdue, add_days
from jobtracker.errors import ValidationError, DuplicateError, NotFoundError
from jobtracker.validation import validate_job_row, validate_email

class TestDates(unittest.TestCase):
    def test_parse_iso(self): self.assertEqual(parse_date("2027-01-15"), date(2027, 1, 15))
    def test_parse_empty(self): self.assertIsNone(parse_date(""))
    def test_parse_invalid(self):
        with self.assertRaises(ValidationError): parse_date("15/01/2027")
    def test_days_until(self): self.assertEqual(days_until(date(2027, 1, 20), TODAY), 5)
    def test_overdue(self): self.assertTrue(is_overdue(date(2027, 1, 14), TODAY))
    def test_not_overdue_today(self): self.assertFalse(is_overdue(TODAY, TODAY))
    def test_add_days(self): self.assertEqual(add_days(TODAY, 3), date(2027, 1, 18))

class TestValidation(unittest.TestCase):
    def test_title_required(self):
        with self.assertRaises(ValidationError): validate_job_row({"company": "X"})
    def test_company_required(self):
        with self.assertRaises(ValidationError): validate_job_row({"title": "X"})
    def test_unknown_role_type(self):
        with self.assertRaises(ValidationError):
            validate_job_row({"title": "X", "company": "Y", "role_type": "astronaut"})
    def test_salary_range_checked(self):
        with self.assertRaises(ValidationError):
            validate_job_row({"title": "X", "company": "Y", "salary_min": 90000, "salary_max": 80000})
    def test_salary_parsing(self):
        row = validate_job_row({"title": "X", "company": "Y", "salary_min": "$70,000"})
        self.assertEqual(row["salary_min"], 70000)
    def test_bad_url_rejected(self):
        with self.assertRaises(ValidationError):
            validate_job_row({"title": "X", "company": "Y", "url": "example.com/job"})
    def test_email_validation(self):
        self.assertEqual(validate_email("a@example.com"), "a@example.com")
        with self.assertRaises(ValidationError): validate_email("not-an-email")

class TestRepositoryJobs(unittest.TestCase):
    def setUp(self): self.repo = make_repo()
    def test_add_and_get_job(self):
        job = add_job(self.repo); self.assertEqual(self.repo.get_job(job.id).company, job.company)
    def test_duplicate_job_rejected(self):
        add_job(self.repo)
        with self.assertRaises(DuplicateError): add_job(self.repo)
    def test_missing_job(self):
        with self.assertRaises(NotFoundError): self.repo.get_job(999)
    def test_filter_by_role(self):
        add_job(self.repo); add_job(self.repo, title="IT Support", company="Other (synthetic)", role_type="it-support")
        self.assertEqual(len(self.repo.list_jobs(role_type="it-support")), 1)
    def test_filter_by_location(self):
        add_job(self.repo); add_job(self.repo, title="Dev", company="Syd (synthetic)", location="Sydney NSW")
        self.assertEqual(len(self.repo.list_jobs(location="Melbourne")), 1)
    def test_synthetic_flag_kept(self):
        self.assertTrue(add_job(self.repo).synthetic)

if __name__ == "__main__":
    unittest.main()
