import re
from dataclasses import dataclass
from datetime import date, datetime


@dataclass
class Rule:
    rule_id: str
    name: str
    severity: str


RULES: list[Rule] = [
    Rule("QA_002", "Null_Queue_ID", "Critical"),
    Rule("QA_016", "Invalid_Status_Transition", "Critical"),
    Rule("QA_017", "Invalid_Project_ID_Format", "Critical"),
    Rule("QA_003", "Null_Capacity", "High"),
    Rule("QA_004", "Null_Fuel_Type", "High"),
    Rule("QA_007", "Negative_Values", "High"),
    Rule("QA_008", "Duplicate_Queue_ID", "High"),
    Rule("QA_005", "Null_Location_Data", "Medium"),
    Rule("QA_006", "Missing_Interconnection", "Medium"),
    Rule("QA_011", "Fuel_Type_Mismatch", "Medium"),
    Rule("QA_012", "COD_Inconsistency", "Medium"),
    Rule("QA_013", "COD_Empty", "Medium"),
    Rule("QA_009", "Developer_Changed", "Low"),
]


PROJECT_ID_RE = re.compile(r"^[A-Z]{1,2}\d+-\d+[A-Z]?$")

FORBIDDEN_TRANSITIONS: dict[str, set[str]] = {
    "Active": {"Withdrawn", "In Service"},
    "Withdrawn": {"In Service"},
}

COD_REQUIRED_STATUSES = {"Engineering and Procurement", "Under Construction", "Active"}


def _violation(rule: Rule, row: dict, message: str) -> dict:
    return {
        "rule_id": rule.rule_id,
        "rule_name": rule.name,
        "severity": rule.severity,
        "project_id": row.get("project_id", ""),
        "queue_id": row.get("queue_id", ""),
        "error_message": message,
    }


def is_blank(value) -> bool:
    return value is None or str(value).strip() == ""


def _float(value) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _parse_date(value: str) -> date | None:
    if is_blank(value):
        return None
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%Y/%m/%d", "%d-%b-%Y", "%d-%b-%y"):
        try:
            return datetime.strptime(value.strip(), fmt).date()
        except ValueError:
            continue
    return None


def _qa002(rule, current, _):
    return [
        _violation(rule, r, "queue_id is null or empty")
        for r in current
        if is_blank(r.get("queue_id"))
    ]


def _qa016(rule, current, hist):
    violations = []
    for r in current:
        prev = hist.get(r.get("queue_id"))
        if not prev:
            continue
        curr_s, prev_s = r.get("status", ""), prev.get("status", "")
        if prev_s in FORBIDDEN_TRANSITIONS.get(curr_s, set()):
            violations.append(
                _violation(rule, r, f"Illegal transition: '{prev_s}' → '{curr_s}'")
            )
    return violations


def _qa017(rule, current, _):
    violations = []
    for r in current:
        pid = str(r.get("project_id") or "").strip()
        if not PROJECT_ID_RE.match(pid):
            violations.append(
                _violation(
                    rule, r, f"project_id '{pid}' does not match expected pattern"
                )
            )
    return violations


def _qa003(rule, current, _):
    violations = []
    for r in current:
        if r.get("status") == "Withdrawn":
            continue
        missing = [col for col in ("mw_energy", "mw_mfo") if is_blank(r.get(col))]
        if missing:
            violations.append(
                _violation(rule, r, f"Missing capacity field(s): {', '.join(missing)}")
            )
    return violations


def _qa004(rule, current, _):
    return [
        _violation(rule, r, "technology (fuel type) is null or empty")
        for r in current
        if is_blank(r.get("technology"))
    ]


def _qa007(rule, current, _):
    violations = []
    for r in current:
        for col in ("mw_energy", "mw_mfo", "voltage"):
            val = _float(r.get(col))
            if val is not None and val < 0:
                violations.append(
                    _violation(rule, r, f"Negative value in '{col}': {val}")
                )
    return violations


def _qa008(rule, current, _):
    counts: dict[str, list[dict]] = {}
    for r in current:
        qid = r.get("queue_id")
        if qid:
            counts.setdefault(qid, []).append(r)

    return [
        _violation(
            rule,
            rows[0],
            f"queue_id '{qid}' appears {len(rows)} times. Conflicting projects: {', '.join(str(r.get('project_id', '')) for r in rows)}",
        )
        for qid, rows in counts.items()
        if len(rows) > 1
    ]


def _qa005(rule, current, _):
    violations = []
    for r in current:
        if r.get("status") == "Withdrawn":
            continue
        missing = [col for col in ("state", "county") if is_blank(r.get(col))]
        if missing:
            violations.append(
                _violation(rule, r, f"Missing location field(s): {', '.join(missing)}")
            )
    return violations


def _qa006(rule, current, _):
    return [
        _violation(rule, r, "poi (point of interconnection) is null or empty")
        for r in current
        if r.get("status") != "Withdrawn" and is_blank(r.get("poi"))
    ]


def _qa011(rule, current, hist):
    violations = []
    for r in current:
        prev = hist.get(r.get("queue_id"))
        if not prev:
            continue
        curr_t, prev_t = r.get("technology", ""), prev.get("technology", "")
        if curr_t != prev_t:
            violations.append(
                _violation(rule, r, f"technology changed from '{prev_t}' to '{curr_t}'")
            )
    return violations


def _qa012(rule, current, _):
    today = date.today()
    violations = []
    for r in current:
        if r.get("status") != "Active":
            continue
        cod = _parse_date(r.get("expected_cod", ""))
        if cod and cod < today:
            violations.append(
                _violation(
                    rule,
                    r,
                    f"Status is Active but expected_cod '{r.get('expected_cod')}' is in the past",
                )
            )
    return violations


def _qa013(rule, current, _):
    return [
        _violation(rule, r, f"Status is '{r.get('status')}' but expected_cod is empty")
        for r in current
        if r.get("status") in COD_REQUIRED_STATUSES and is_blank(r.get("expected_cod"))
    ]


def _qa009(rule, current, hist):
    violations = []
    for r in current:
        prev = hist.get(r.get("queue_id"))
        if not prev:
            continue
        curr_d, prev_d = r.get("developer", ""), prev.get("developer", "")
        if curr_d != prev_d:
            violations.append(
                _violation(rule, r, f"developer changed from '{prev_d}' to '{curr_d}'")
            )
    return violations


CHECKS = {
    "QA_002": _qa002,
    "QA_016": _qa016,
    "QA_017": _qa017,
    "QA_003": _qa003,
    "QA_004": _qa004,
    "QA_007": _qa007,
    "QA_008": _qa008,
    "QA_005": _qa005,
    "QA_006": _qa006,
    "QA_011": _qa011,
    "QA_012": _qa012,
    "QA_013": _qa013,
    "QA_009": _qa009,
}
