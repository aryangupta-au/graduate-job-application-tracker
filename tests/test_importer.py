import unittest
from helpers import make_repo
from jobtracker.importer import import_csv, import_json
from jobtracker.errors import ValidationError

CSV = """title,company,location,role_type,description,closing_date,synthetic
Graduate Developer,Example A (synthetic),Melbourne VIC,software-developer,Python React,2027-01-20,true
,Example B (synthetic),Melbourne VIC,software-developer,No title,2027-01-20,true
Graduate Developer,Example A (synthetic),Melbourne VIC,software-developer,Python React,2027-01-20,true
Bad Role,Example C (synthetic),Melbourne VIC,astronaut,Nope,2027-01-20,true
"""

class TestImporter(unittest.TestCase):
    def setUp(self): self.repo = make_repo()
    def test_csv_imports_valid_rows(self):
        result = import_csv(self.repo, CSV); self.assertEqual(len(result.imported), 1)
    def test_csv_quarantines_bad_rows(self):
        result = import_csv(self.repo, CSV); self.assertEqual(len(result.quarantine), 2)
    def test_csv_counts_duplicates(self):
        result = import_csv(self.repo, CSV); self.assertEqual(result.duplicates, 1)
    def test_quarantine_keeps_reason_and_raw(self):
        result = import_csv(self.repo, CSV)
        first = result.quarantine.rows[0]
        self.assertIn("title", first.reason); self.assertEqual(first.row_number, 2)
    def test_summary_shape(self):
        summary = import_csv(self.repo, CSV).summary()
        self.assertEqual(summary["imported"], 1); self.assertEqual(summary["quarantined"], 2)
    def test_json_list_import(self):
        text = '[{"title":"Dev","company":"Example (synthetic)","role_type":"software-developer"}]'
        self.assertEqual(len(import_json(self.repo, text).imported), 1)
    def test_json_object_import(self):
        text = '{"jobs":[{"title":"Dev","company":"Example (synthetic)"}]}'
        self.assertEqual(len(import_json(self.repo, text).imported), 1)
    def test_invalid_json_rejected(self):
        with self.assertRaises(ValidationError): import_json(self.repo, "{not json")
    def test_json_wrong_shape_rejected(self):
        with self.assertRaises(ValidationError): import_json(self.repo, '{"nope": 1}')
    def test_non_object_row_quarantined(self):
        result = import_json(self.repo, '["just a string"]')
        self.assertEqual(len(result.quarantine), 1)
    def test_reimport_is_duplicate_not_error(self):
        import_csv(self.repo, CSV)
        again = import_csv(self.repo, CSV)
        self.assertEqual(len(again.imported), 0); self.assertGreaterEqual(again.duplicates, 1)

if __name__ == "__main__":
    unittest.main()
