import io, json, unittest
from contextlib import redirect_stdout, redirect_stderr
from helpers import make_repo, add_job, TODAY
from jobtracker.api import handle_request
from jobtracker.auth import token_is_valid, bearer_token
from jobtracker.cli import main
from jobtracker.reporting import report_html, report_json
from jobtracker.exporters import applications_csv, export_json
from jobtracker.seed import seed_demo

class TestApi(unittest.TestCase):
    def setUp(self):
        self.repo = make_repo(); self.job = add_job(self.repo)
    def test_health(self):
        status, payload = handle_request(self.repo, "GET", "/health")
        self.assertEqual(status, 200); self.assertEqual(payload["status"], "ok")
    def test_list_jobs(self):
        status, payload = handle_request(self.repo, "GET", "/jobs")
        self.assertEqual(len(payload["jobs"]), 1)
    def test_create_application_and_transition(self):
        status, payload = handle_request(self.repo, "POST", "/applications?today=2027-01-15",
                                         {"job_id": self.job.id})
        self.assertEqual(status, 201)
        app_id = payload["application"]["id"]
        status, payload = handle_request(self.repo, "POST",
            f"/applications/{app_id}/transition?today=2027-01-16", {"stage": "applied"})
        self.assertEqual(payload["application"]["stage"], "applied")
    def test_invalid_transition_is_400(self):
        _, payload = handle_request(self.repo, "POST", "/applications", {"job_id": self.job.id})
        status, _ = handle_request(self.repo, "POST",
            f"/applications/{payload['application']['id']}/transition", {"stage": "offer"})
        self.assertEqual(status, 400)
    def test_write_requires_token_when_configured(self):
        status, _ = handle_request(self.repo, "POST", "/jobs",
            {"title": "X", "company": "Y"}, token="", expected_token="secret")
        self.assertEqual(status, 401)
    def test_write_with_token(self):
        status, _ = handle_request(self.repo, "POST", "/jobs",
            {"title": "X", "company": "Y (synthetic)"}, token="secret", expected_token="secret")
        self.assertEqual(status, 201)
    def test_unknown_route_404(self):
        status, _ = handle_request(self.repo, "GET", "/nope"); self.assertEqual(status, 404)
    def test_analytics_endpoint(self):
        status, payload = handle_request(self.repo, "GET", "/analytics?today=2027-01-15")
        self.assertEqual(status, 200); self.assertIn("funnel", payload)
    def test_skill_gap_endpoint(self):
        status, payload = handle_request(self.repo, "GET", "/skill-gap?skills=Python,React")
        self.assertEqual(status, 200); self.assertIn("coverage_percent", payload)
    def test_questions_endpoint(self):
        status, payload = handle_request(self.repo, "GET", "/interview-questions?category=technical")
        self.assertTrue(payload["questions"])

class TestAuth(unittest.TestCase):
    def test_no_token_configured_allows_local(self): self.assertTrue(token_is_valid("", ""))
    def test_wrong_token_rejected(self): self.assertFalse(token_is_valid("no", "secret"))
    def test_bearer_parsing(self): self.assertEqual(bearer_token("Bearer abc123"), "abc123")

class TestReportingExportSeed(unittest.TestCase):
    def setUp(self): self.repo = make_repo(); seed_demo(self.repo, TODAY)
    def test_seed_is_labelled_synthetic(self):
        self.assertTrue(all(j.synthetic for j in self.repo.list_jobs()))
    def test_html_report_escapes_and_discloses(self):
        html = report_html(self.repo, TODAY, ["Python"])
        self.assertIn("synthetic", html); self.assertIn("Job Search Report", html)
    def test_json_report(self):
        payload = json.loads(report_json(self.repo, TODAY, ["Python"]))
        self.assertIn("skill_gap", payload)
    def test_csv_export_header(self):
        self.assertTrue(applications_csv(self.repo).startswith("application_id,company"))
    def test_json_export(self):
        payload = json.loads(export_json(self.repo, TODAY))
        self.assertEqual(len(payload["applications"]), 3)

class TestCli(unittest.TestCase):
    def run_cli(self, argv):
        out = io.StringIO()
        with redirect_stdout(out):
            code = main(argv)
        return code, out.getvalue()
    def test_cli_seed_and_analytics(self):
        import tempfile, os
        with tempfile.TemporaryDirectory() as tmp:
            db = os.path.join(tmp, "t.db")
            code, _ = self.run_cli(["--db", db, "--today", "2027-01-15", "seed-demo"])
            self.assertEqual(code, 0)
            code, out = self.run_cli(["--db", db, "--today", "2027-01-15", "analytics"])
            self.assertEqual(code, 0); self.assertIn("funnel", json.loads(out))
    def test_cli_skill_gap(self):
        import tempfile, os
        with tempfile.TemporaryDirectory() as tmp:
            db = os.path.join(tmp, "t.db")
            self.run_cli(["--db", db, "--today", "2027-01-15", "seed-demo"])
            code, out = self.run_cli(["--db", db, "skill-gap", "--skills", "Python,React"])
            self.assertEqual(code, 0); self.assertIn("missing_ranked_by_demand", json.loads(out))
    def test_cli_error_returns_1(self):
        import tempfile, os
        with tempfile.TemporaryDirectory() as tmp:
            db = os.path.join(tmp, "t.db")
            err = io.StringIO()
            with redirect_stderr(err):
                code = main(["--db", db, "transition", "999", "applied"])
            self.assertEqual(code, 1)

if __name__ == "__main__":
    unittest.main()
