import pytest
from qa_validator import validate


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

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


def violation_ids(violations):
    return [v["rule_id"] for v in violations]


# ---------------------------------------------------------------------------
# QA_002 — Null_Queue_ID
# ---------------------------------------------------------------------------

def test_qa002_flags_null_queue_id():
    rows = [make_row(project_id="AZ1-001", queue_id="")]
    result = validate(rows)
    assert "QA_002" in violation_ids(result)


def test_qa002_does_not_flag_when_queue_id_present():
    rows = [make_row(project_id="AZ1-001", queue_id="AZ1-001")]
    result = validate(rows)
    assert "QA_002" not in violation_ids(result)


# ---------------------------------------------------------------------------
# QA_007 — Negative_Values
# ---------------------------------------------------------------------------

def test_qa007_flags_negative_mw_energy():
    rows = [make_row(mw_energy="-50")]
    result = validate(rows)
    assert "QA_007" in violation_ids(result)


def test_qa007_flags_negative_voltage():
    rows = [make_row(voltage="-34.5")]
    result = validate(rows)
    assert "QA_007" in violation_ids(result)


def test_qa007_does_not_flag_zero():
    rows = [make_row(mw_energy="0", mw_mfo="0", voltage="0")]
    result = validate(rows)
    assert "QA_007" not in violation_ids(result)


# ---------------------------------------------------------------------------
# QA_008 — Duplicate_Queue_ID
# ---------------------------------------------------------------------------

def test_qa008_flags_duplicate_queue_id():
    rows = [
        make_row(project_id="AZ1-001", queue_id="AZ1-999"),
        make_row(project_id="AZ1-002", queue_id="AZ1-999"),
    ]
    result = validate(rows)
    assert "QA_008" in violation_ids(result)


def test_qa008_does_not_flag_unique_queue_ids():
    rows = [
        make_row(project_id="AZ1-001", queue_id="AZ1-001"),
        make_row(project_id="AZ1-002", queue_id="AZ1-002"),
    ]
    result = validate(rows)
    assert "QA_008" not in violation_ids(result)


# ---------------------------------------------------------------------------
# QA_012 — COD_Inconsistency
# ---------------------------------------------------------------------------

def test_qa012_flags_active_with_past_cod():
    rows = [make_row(status="Active", expected_cod="2020-01-01")]
    result = validate(rows)
    assert "QA_012" in violation_ids(result)


def test_qa012_does_not_flag_future_cod():
    rows = [make_row(status="Active", expected_cod="2099-12-31")]
    result = validate(rows)
    assert "QA_012" not in violation_ids(result)


def test_qa012_does_not_flag_withdrawn():
    rows = [make_row(status="Withdrawn", expected_cod="2020-01-01")]
    result = validate(rows)
    assert "QA_012" not in violation_ids(result)


# ---------------------------------------------------------------------------
# QA_013 — COD_Empty
# ---------------------------------------------------------------------------

def test_qa013_flags_active_with_empty_cod():
    rows = [make_row(status="Active", expected_cod="")]
    result = validate(rows)
    assert "QA_013" in violation_ids(result)


def test_qa013_flags_under_construction_with_empty_cod():
    rows = [make_row(status="Under Construction", expected_cod="")]
    result = validate(rows)
    assert "QA_013" in violation_ids(result)


def test_qa013_does_not_flag_withdrawn_with_empty_cod():
    rows = [make_row(status="Withdrawn", expected_cod="")]
    result = validate(rows)
    assert "QA_013" not in violation_ids(result)


# ---------------------------------------------------------------------------
# QA_016 — Invalid_Status_Transition
# ---------------------------------------------------------------------------

def test_qa016_flags_withdrawn_to_active():
    rows = [
        make_historical(project_id="AZ1-001", queue_id="AZ1-001", status="Withdrawn"),
        make_row(project_id="AZ1-001", queue_id="AZ1-001", status="Active"),
    ]
    result = validate(rows)
    assert "QA_016" in violation_ids(result)


def test_qa016_flags_in_service_to_active():
    rows = [
        make_historical(project_id="AZ1-001", queue_id="AZ1-001", status="In Service"),
        make_row(project_id="AZ1-001", queue_id="AZ1-001", status="Active"),
    ]
    result = validate(rows)
    assert "QA_016" in violation_ids(result)


def test_qa016_does_not_flag_valid_transition():
    rows = [
        make_historical(project_id="AZ1-001", queue_id="AZ1-001", status="Active"),
        make_row(project_id="AZ1-001", queue_id="AZ1-001", status="Under Construction"),
    ]
    result = validate(rows)
    assert "QA_016" not in violation_ids(result)


# ---------------------------------------------------------------------------
# QA_017 — Invalid_Project_ID_Format
# ---------------------------------------------------------------------------

def test_qa017_flags_lowercase_project_id():
    rows = [make_row(project_id="az1-001", queue_id="az1-001")]
    result = validate(rows)
    assert "QA_017" in violation_ids(result)


def test_qa017_flags_numeric_only_project_id():
    rows = [make_row(project_id="1-456", queue_id="1-456")]
    result = validate(rows)
    assert "QA_017" in violation_ids(result)


def test_qa017_does_not_flag_valid_format():
    for pid in ["AH1-541", "AF1-291A", "B2-100", "ZZ9-999Z"]:
        rows = [make_row(project_id=pid, queue_id=pid)]
        result = validate(rows)
        assert "QA_017" not in violation_ids(result), f"False positive for {pid}"
