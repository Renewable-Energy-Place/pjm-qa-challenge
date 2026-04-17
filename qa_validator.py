import csv
import sys
from datetime import date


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

    A "current" record has an empty end_date.
    A "historical" record has end_date populated.

    Returns a list of violation dicts with keys:
        rule_id, rule_name, severity, project_id, queue_id, error_message
    """
    violations = []

    current = [r for r in rows if not r["end_date"].strip()]
    historical = [r for r in rows if r["end_date"].strip()]

    # Build a lookup: queue_id → most recent historical record
    # Hint: end_date can be used to find the most recent one.
    latest_historical: dict[str, dict] = {}
    # TODO: populate latest_historical

    # ---------------------------------------------------------------------------
    # QA_002 — Null_Queue_ID (Critical)
    # Rule: any current record with no queue_id
    # ---------------------------------------------------------------------------
    for r in current:
        pass  # TODO

    # ---------------------------------------------------------------------------
    # QA_003 — Null_Capacity (High)
    # Rule: current non-Withdrawn records with mw_energy or mw_mfo empty
    # ---------------------------------------------------------------------------
    for r in current:
        pass  # TODO

    # ---------------------------------------------------------------------------
    # QA_004 — Null_Fuel_Type (High)
    # Rule: current records with no technology
    # ---------------------------------------------------------------------------
    for r in current:
        pass  # TODO

    # ---------------------------------------------------------------------------
    # QA_005 — Null_Location_Data (Medium)
    # Rule: current non-Withdrawn records with no state or county
    # ---------------------------------------------------------------------------
    for r in current:
        pass  # TODO

    # ---------------------------------------------------------------------------
    # QA_006 — Missing_Interconnection (Medium)
    # Rule: current non-Withdrawn records with no poi
    # ---------------------------------------------------------------------------
    for r in current:
        pass  # TODO

    # ---------------------------------------------------------------------------
    # QA_007 — Negative_Values (High)
    # Rule: current records with negative mw_energy, mw_mfo, or voltage
    # ---------------------------------------------------------------------------
    for r in current:
        pass  # TODO

    # ---------------------------------------------------------------------------
    # QA_008 — Duplicate_Queue_ID (High)
    # Rule: same queue_id appears in more than one current record
    # ---------------------------------------------------------------------------
    pass  # TODO

    # ---------------------------------------------------------------------------
    # QA_009 — Developer_Changed (Low)
    # Rule: developer changed vs the most recent historical record for same queue_id
    # ---------------------------------------------------------------------------
    for r in current:
        pass  # TODO

    # ---------------------------------------------------------------------------
    # QA_011 — Fuel_Type_Mismatch (Medium)
    # Rule: technology changed vs the most recent historical record for same queue_id
    # ---------------------------------------------------------------------------
    for r in current:
        pass  # TODO

    # ---------------------------------------------------------------------------
    # QA_012 — COD_Inconsistency (Medium)
    # Rule: status is Active but expected_cod is a date in the past
    # Note: date format may not always be consistent — handle parsing errors.
    # ---------------------------------------------------------------------------
    for r in current:
        pass  # TODO

    # ---------------------------------------------------------------------------
    # QA_013 — COD_Empty (Medium)
    # Rule: status in (Engineering and Procurement, Under Construction, Active)
    #       but expected_cod is empty
    # ---------------------------------------------------------------------------
    for r in current:
        pass  # TODO

    # ---------------------------------------------------------------------------
    # QA_016 — Invalid_Status_Transition (Critical)
    # Rule: for the same queue_id, current status is an illegal transition from
    #       the previous record's status.
    #       Invalid: Withdrawn → Active, In Service → Active, In Service → Withdrawn
    # ---------------------------------------------------------------------------
    for r in current:
        pass  # TODO

    # ---------------------------------------------------------------------------
    # QA_017 — Invalid_Project_ID_Format (Critical)
    # Rule: project_id does not match ^[A-Z]{1,2}\d+-\d+[A-Z]?$
    # ---------------------------------------------------------------------------
    for r in current:
        pass  # TODO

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
