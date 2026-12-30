from dataclasses import dataclass, asdict

@dataclass
class QuarantinedRow:
    row_number: int
    reason: str
    raw: dict
    def to_dict(self):
        return asdict(self)

class Quarantine:
    """Rows that failed import validation, kept for review instead of dropped."""
    def __init__(self):
        self.rows = []
    def add(self, row_number, reason, raw):
        self.rows.append(QuarantinedRow(row_number, reason, dict(raw)))
    def __len__(self):
        return len(self.rows)
    def summary(self):
        reasons = {}
        for row in self.rows:
            reasons[row.reason] = reasons.get(row.reason, 0) + 1
        return {"quarantined": len(self.rows), "reasons": reasons}
    def to_dicts(self):
        return [r.to_dict() for r in self.rows]
