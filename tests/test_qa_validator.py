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


# Write at least 5 tests below.
