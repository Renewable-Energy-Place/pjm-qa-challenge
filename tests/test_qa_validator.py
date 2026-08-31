import pytest
from qa_validator import validate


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


def test_valid_data_produces_no_violations():
    """A perfect row should pass all QA checks."""
    good_row = make_row()
    violations = validate([good_row])
    assert len(violations) == 0

def test_qa_002_null_queue_id():
    """QA_002: Missing queue_id on a current record."""
    bad_row = make_row(queue_id="") 
    violations = validate([bad_row])
    assert len(violations) == 1
    assert violations[0]["rule_id"] == "QA_002"

def test_qa_007_negative_capacity():
    """QA_007: Negative values are not allowed."""
    bad_row = make_row(mw_energy="-50.0")
    violations = validate([bad_row])
    assert len(violations) == 1
    assert violations[0]["rule_id"] == "QA_007"
    assert "mw_energy" in violations[0]["error_message"]

def test_qa_012_active_cod_in_past():
    """QA_012: Active projects cannot have an expected_cod in the past."""
    # Using a date that is definitely in the past
    bad_row = make_row(status="Active", expected_cod="2020-01-01")
    violations = validate([bad_row])
    assert len(violations) == 1
    assert violations[0]["rule_id"] == "QA_012"

def test_qa_008_duplicate_current_records():
    """QA_008: A queue_id cannot have multiple current records."""
    row1 = make_row(queue_id="DUP-123")
    row2 = make_row(queue_id="DUP-123", project_id="AZ1-002")
    violations = validate([row1, row2])
    
    # Both rows should be flagged for the same duplicate queue_id
    assert len(violations) == 2
    assert violations[0]["rule_id"] == "QA_008"
    assert violations[1]["rule_id"] == "QA_008"
