import csv
import sys


INPUT_FILE = "data/pjm_projects.csv"
OUTPUT_FILE = "qa_report.csv"

REPORT_COLUMNS = ["rule_id", "rule_name", "severity", "project_id", "queue_id", "error_message"]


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
    violations = []
    # TODO: implement
    return violations


def write_report(violations: list[dict], filepath: str) -> None:
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=REPORT_COLUMNS)
        writer.writeheader()
        writer.writerows(violations)


if __name__ == "__main__":
    input_path = sys.argv[1] if len(sys.argv) > 1 else INPUT_FILE
    output_path = sys.argv[2] if len(sys.argv) > 2 else OUTPUT_FILE

    rows = load_data(input_path)
    violations = validate(rows)
    write_report(violations, output_path)

    print(f"Done. {len(violations)} violations written to {output_path}")
