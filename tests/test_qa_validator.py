import pytest
from rules import (
    RULES,
    _qa002,
    _qa008,
    _qa016,
    _qa017,
    _qa012,
)


def make_row(**kwargs):
    """Return a minimal valid current record, overriding any field via kwargs."""
    base = {
        "project_id": "AZ1-001",
        "queue_id": "AZ1-001",
        "name": "Test Project",
        "status": "Active",
        "technology": "Solar",
        "mw_energy": "100",
        "mw_mfo": "100",
        "voltage": "138",
        "state": "OH",
        "county": "Franklin",
        "poi": "Franklin Sub 138kV",
        "developer": "Test Developer LLC",
        "expected_cod": "2027-06-01",
        "cod_origin": "gia",
        "latest_study_date": "2025-01-15",
        "interconnection_cost_usd": "4000000",
        "interconnection_cost_usd_per_w_mw_energy": "40.0",
        "end_date": "",
    }
    base.update(kwargs)
    return base


def make_historical(**kwargs):
    """Return a minimal historical record (end_date populated)."""
    row = make_row(**kwargs)
    if not row["end_date"]:
        row["end_date"] = "2026-01-01 00:00:00.000"
    return row


RULE = {r.rule_id: r for r in RULES}


def hist(*rows) -> dict:
    """Build hist_by_qid from historical rows, keyed by queue_id."""
    return {r["queue_id"]: r for r in rows}




# Write at least 5 tests below.
def test_qa002_flags_missing_queue_id():
    """A current record with no queue_id must produce exactly one QA_002 violation."""
    violations = _qa002(
        RULE["QA_002"], [make_row(queue_id=""), make_row(queue_id="Q1")], {}
    )
    assert len(violations) == 1
    assert violations[0]["rule_id"] == "QA_002"


def test_qa008_flags_duplicate_queue_id():
    """Two current records sharing a queue_id must produce one violation listing both project_ids."""
    rows = [
        make_row(project_id="AZ1-001", queue_id="Q1"),
        make_row(project_id="AZ1-002", queue_id="Q1"),
    ]
    violations = _qa008(RULE["QA_008"], rows, {})
    assert len(violations) == 1
    assert "AZ1-001" in violations[0]["error_message"]
    assert "AZ1-002" in violations[0]["error_message"]


@pytest.mark.parametrize("prev_status, curr_status", [
    ("Withdrawn",  "Active"),
    ("In Service", "Active"),
    ("In Service", "Withdrawn"),
])
def test_qa016_flags_forbidden_transitions(prev_status, curr_status):
    """Every forbidden status transition must be caught."""
    current = [make_row(status=curr_status)]
    hist    = {make_historical(status=prev_status)["queue_id"]: make_historical(status=prev_status)}
    violations = _qa016(RULE["QA_016"], current, hist)
    assert len(violations) == 1
    assert prev_status in violations[0]["error_message"]



def test_qa017_flags_invalid_project_id_format():
    """project_ids that don't match the pattern must be flagged; valid ones must pass."""
    rows = [make_row(project_id="bad_id"), make_row(project_id="AZ1-001")]
    violations = _qa017(RULE["QA_017"], rows, {})
    assert len(violations) == 1
    assert "bad_id" in violations[0]["error_message"]


# despite the severity is medium, i consider it important because the date can be parsed incorrectly
def test_qa012_flags_active_project_with_past_cod():
    """An Active project whose expected_cod is in the past must produce a QA_012 violation."""
    violations = _qa012(RULE["QA_012"], [make_row(status="Active", expected_cod="2000-01-01")], {})
    assert len(violations) == 1
    assert violations[0]["rule_id"] == "QA_012"
