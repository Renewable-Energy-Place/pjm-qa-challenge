import csv
import sys
import os
from dotenv import load_dotenv
from rules import RULES, CHECKS, is_blank

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

INPUT_FILE = os.getenv("INPUT_FILE")
OUTPUT_FILE = os.getenv("OUTPUT_FILE")

REPORT_COLUMNS = [
    "rule_id",
    "rule_name",
    "severity",
    "project_id",
    "queue_id",
    "error_message",
]


def load_data(filepath: str) -> list[dict]:
    """Load all rows from the CSV. Returns a list of dicts."""
    with open(filepath, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def validate(rows: list[dict]) -> list[dict]:
    """
    Run all QA rules against the dataset.
    Returns a list of violation dicts with keys:
        rule_id, rule_name, severity, project_id, queue_id, error_message
    """
    current    = [r for r in rows if is_blank(r.get("end_date"))]
    historical = [r for r in rows if not is_blank(r.get("end_date"))]
    
    historical.sort(key=lambda r: r.get("end_date", ""), reverse=True)
    hist_by_qid: dict[str, dict] = {}
    for r in historical:
        qid = r.get("queue_id")
        if qid and qid not in hist_by_qid:
            hist_by_qid[qid] = r
    
    violations: list[dict] = []

    for rule in RULES:
        check = CHECKS[rule.rule_id]
        violations.extend(check(rule,current,hist_by_qid))

    return violations


def write_report(violations: list[dict], filepath: str) -> None:
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=REPORT_COLUMNS)
        writer.writeheader()
        writer.writerows(violations)


if __name__ == "__main__":
    input_path = sys.argv[1] if len(sys.argv) > 1 else INPUT_FILE
    output_path = sys.argv[2] if len(sys.argv) > 2 else OUTPUT_FILE

    rows = load_data(str(input_path))
    violations = validate(rows)
    write_report(violations, str(output_path))

    print(f"Done. {len(violations)} violations written to {output_path}")
