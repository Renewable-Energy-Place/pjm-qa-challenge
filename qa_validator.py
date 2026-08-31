"""
Data-quality validation module for the PJM interconnection queue dataset.
"""

import csv
import re
import sys
from datetime import datetime

INPUT_FILE = "data/pjm_projects.csv"
OUTPUT_FILE = "qa_report.csv"

REPORT_COLUMNS = ["rule_id", "rule_name", "severity", "project_id", "queue_id", "error_message"]

RULES = {
    "QA_002": ("Null_Queue_ID", "Critical"),
    "QA_003": ("Null_Capacity", "High"),
    "QA_004": ("Null_Fuel_Type", "High"),
    "QA_005": ("Null_Location_Data", "Medium"),
    "QA_006": ("Missing_Interconnection", "Medium"),
    "QA_007": ("Negative_Values", "High"),
    "QA_008": ("Duplicate_Queue_ID", "High"),
    "QA_009": ("Developer_Changed", "Low"),
    "QA_011": ("Fuel_Type_Mismatch", "Medium"),
    "QA_012": ("COD_Inconsistency", "Medium"),
    "QA_013": ("COD_Empty", "Medium"),
    "QA_016": ("Invalid_Status_Transition", "Critical"),
    "QA_017": ("Invalid_Project_ID_Format", "Critical"),
}

PROJECT_ID_PATTERN = re.compile(r"^[A-Z]{1,2}\d+-\d+[A-Z]?$")

INVALID_TRANSITIONS = {
    ("Withdrawn", "Active"),
    ("In Service", "Active"),
    ("In Service", "Withdrawn"),
}

STATUSES_REQUIRING_COD = {"Engineering and Procurement", "Under Construction", "Active"}

DATE_FORMATS = [
    "%Y-%m-%d %H:%M:%S.%f",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d",
    "%m/%d/%Y",
    "%m-%d-%Y",
    "%Y/%m/%d",
]

def is_blank(val):
    return val is None or str(val).strip() == ""

def is_current(row):
    return is_blank(row.get("end_date"))

def parse_float(val):
    if is_blank(val):
        return None
    try:
        return float(str(val).strip())
    except ValueError:
        return None

def parse_date(val):
    if is_blank(val):
        return None
    text = str(val).strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    return None

def create_violation(rule_id, project_id, queue_id, message):
    rule_name, severity = RULES[rule_id]
    return {
        "rule_id": rule_id,
        "rule_name": rule_name,
        "severity": severity,
        "project_id": project_id,
        "queue_id": queue_id,
        "error_message": message,
    }

def group_by_queue(rows):
    groups = {}
    for row in rows:
        qid = row.get("queue_id")
        if not qid:
            continue
        
        if qid not in groups:
            groups[qid] = {"current": [], "historical": []}
        
        if is_current(row):
            groups[qid]["current"].append(row)
        else:
            groups[qid]["historical"].append(row)
            
    return groups

def get_latest_historical(historical_rows):
    valid_dates = []
    for r in historical_rows:
        d = parse_date(r.get("end_date"))
        if d:
            valid_dates.append((d, r))
            
    if not valid_dates:
        return None
        
    valid_dates.sort(key=lambda x: x[0])
    return valid_dates[-1][1]

def load_data(filepath):
    with open(filepath, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def write_report(violations, filepath):
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=REPORT_COLUMNS)
        writer.writeheader()
        writer.writerows(violations)

def validate(rows):
    violations = []
    groups = group_by_queue(rows)
    today = datetime.now().date()

    # Pass 1: Single row validations
    for row in rows:
        pid = row.get("project_id", "")
        qid = row.get("queue_id", "")
        status = row.get("status")

        # QA_017
        if is_blank(pid) or not PROJECT_ID_PATTERN.match(pid.strip()):
            violations.append(create_violation("QA_017", pid, qid, f"Invalid project_id format: {pid}"))

        if not is_current(row):
            continue

        # QA_002
        if is_blank(qid):
            violations.append(create_violation("QA_002", pid, qid, "Missing queue_id"))
            
        if status != "Withdrawn":
            # QA_003
            if is_blank(row.get("mw_energy")) and is_blank(row.get("mw_mfo")):
                violations.append(create_violation("QA_003", pid, qid, "Missing capacity data"))
            # QA_005
            if is_blank(row.get("state")) and is_blank(row.get("county")):
                violations.append(create_violation("QA_005", pid, qid, "Missing location data"))
            # QA_006
            if is_blank(row.get("poi")):
                violations.append(create_violation("QA_006", pid, qid, "Missing point of interconnection"))

        # QA_004
        if is_blank(row.get("technology")):
            violations.append(create_violation("QA_004", pid, qid, "Missing technology"))

        # QA_007
        for field in ["mw_energy", "mw_mfo", "voltage"]:
            val = parse_float(row.get(field))
            if val is not None and val < 0:
                violations.append(create_violation("QA_007", pid, qid, f"Negative value found in {field}"))

        # QA_012
        if status == "Active":
            cod = parse_date(row.get("expected_cod"))
            if cod and cod < today:
                violations.append(create_violation("QA_012", pid, qid, "Active project has expected_cod in the past"))

        # QA_013
        if status in STATUSES_REQUIRING_COD and is_blank(row.get("expected_cod")):
            violations.append(create_violation("QA_013", pid, qid, f"Status {status} requires an expected_cod"))

    # Pass 2: Historical/Group validations
    for qid, group in groups.items():
        current_rows = group["current"]
        
        # QA_008
        if len(current_rows) > 1:
            for row in current_rows:
                violations.append(create_violation("QA_008", row.get("project_id", ""), qid, "Duplicate current records for this queue_id"))

        # QA_009, QA_011, QA_016
        latest_hist = get_latest_historical(group["historical"])
        if latest_hist:
            prev_dev = latest_hist.get("developer")
            prev_tech = latest_hist.get("technology")
            prev_status = latest_hist.get("status")

            for row in current_rows:
                pid = row.get("project_id", "")
                cur_dev = row.get("developer")
                cur_tech = row.get("technology")
                cur_status = row.get("status")

                if not is_blank(prev_dev) and not is_blank(cur_dev) and prev_dev.strip() != cur_dev.strip():
                    violations.append(create_violation("QA_009", pid, qid, "Developer changed from previous version"))

                if not is_blank(prev_tech) and not is_blank(cur_tech) and prev_tech.strip() != cur_tech.strip():
                    violations.append(create_violation("QA_011", pid, qid, "Technology changed from previous version"))

                if (prev_status, cur_status) in INVALID_TRANSITIONS:
                    violations.append(create_violation("QA_016", pid, qid, f"Invalid status transition: {prev_status} -> {cur_status}"))

    return violations

if __name__ == "__main__":
    input_path = sys.argv[1] if len(sys.argv) > 1 else INPUT_FILE
    output_path = sys.argv[2] if len(sys.argv) > 2 else OUTPUT_FILE

    dataset = load_data(input_path)
    found_violations = validate(dataset)
    write_report(found_violations, output_path)

    print(f"Done. {len(found_violations)} violations written to {output_path}")