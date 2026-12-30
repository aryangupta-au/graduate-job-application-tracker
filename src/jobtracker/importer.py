import csv, io, json
from dataclasses import dataclass, field
from .errors import DuplicateError, ValidationError
from .quarantine import Quarantine

@dataclass
class ImportResult:
    imported: list = field(default_factory=list)
    duplicates: int = 0
    quarantine: Quarantine = field(default_factory=Quarantine)
    def summary(self):
        return {"imported": len(self.imported), "duplicates": self.duplicates,
                **self.quarantine.summary()}

def _import_rows(repo, rows):
    result = ImportResult()
    seen = {job.dedupe_key() for job in repo.list_jobs()}
    for index, raw in enumerate(rows, start=1):
        if not isinstance(raw, dict):
            result.quarantine.add(index, "row is not an object", {"value": str(raw)})
            continue
        try:
            job = repo.add_job(raw)
        except DuplicateError:
            result.duplicates += 1
            continue
        except ValidationError as exc:
            result.quarantine.add(index, str(exc), raw)
            continue
        if job.dedupe_key() in seen:  # defensive; DB unique constraint normally catches this
            result.duplicates += 1
            continue
        seen.add(job.dedupe_key())
        result.imported.append(job)
    return result

def import_csv(repo, text):
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        raise ValidationError("CSV file has no header row")
    return _import_rows(repo, list(reader))

def import_json(repo, text):
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValidationError(f"Invalid JSON: {exc.msg}") from exc
    rows = payload.get("jobs") if isinstance(payload, dict) else payload
    if not isinstance(rows, list):
        raise ValidationError("JSON must be a list of jobs or an object with a jobs list")
    return _import_rows(repo, rows)

def import_file(repo, path):
    text = open(path, encoding="utf-8").read()
    if str(path).lower().endswith(".json"):
        return import_json(repo, text)
    return import_csv(repo, text)
