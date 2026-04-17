# PJM Interconnection Queue — Data Quality Validation Challenge

## Context

You are joining **REplace**, a renewable energy site selection platform. One of its core
data pipelines ingests PJM's interconnection queue — a public dataset listing all pending,
active, and historical renewable energy projects in the PJM grid region.

The pipeline runs daily and follows a **Slowly Changing Dimension (SCD) Type 2** pattern:
when a project record changes, the old version receives an `end_date` (closing it) and a
new version is inserted with `end_date` empty (the current record). The dataset therefore
contains both **current records** (`end_date` is empty) and **historical records**
(`end_date` is populated).

Your task is to implement a QA validation module that detects data quality issues in this
dataset.

---

## Dataset

The file `data/pjm_projects.csv` contains a snapshot of the pipeline table. Schema:

| Column | Type | Notes |
|--------|------|-------|
| `project_id` | string | Unique project identifier. Expected format: `^[A-Z]{1,2}\d+-\d+[A-Z]?$` (e.g. `AH1-541`, `AF1-291A`) |
| `queue_id` | string | PJM queue identifier |
| `name` | string | Project name |
| `status` | string | `Active`, `Withdrawn`, `In Service`, `Engineering and Procurement`, `Under Construction` |
| `technology` | string | Fuel/energy type (Solar, Wind, Storage, etc.) |
| `mw_energy` | float | Energy capacity in MW |
| `mw_mfo` | float | Maximum facility output in MW |
| `voltage` | float | Interconnection voltage (kV) |
| `state` | string | US state abbreviation |
| `county` | string | County name |
| `poi` | string | Point of Interconnection |
| `developer` | string | Developer company name |
| `expected_cod` | string | Expected Commercial Operation Date (date string or empty) |
| `cod_origin` | string | Source of the COD value |
| `latest_study_date` | string | Date of latest interconnection study (date string or empty) |
| `interconnection_cost_usd` | string | Total interconnection cost in USD |
| `interconnection_cost_usd_per_w_mw_energy` | float | Cost per watt |
| `end_date` | string | Empty = current record; populated = historical (closed) record |

> **Note:** Date fields are not always in a consistent format. Your validator should handle
> this gracefully.

---

## QA Rules

Implement detection for the following 13 rules. Each detected violation must produce one
row in the output report.

| Rule ID | Name | Severity | Description |
|---------|------|----------|-------------|
| QA_002 | Null_Queue_ID | Critical | Any current record with no `queue_id` |
| QA_016 | Invalid_Status_Transition | Critical | For the same `queue_id`, the current `status` is an illegal transition from the previous record. Invalid: `Withdrawn → Active`, `In Service → Active`, `In Service → Withdrawn` |
| QA_017 | Invalid_Project_ID_Format | Critical | `project_id` does not match the expected pattern |
| QA_003 | Null_Capacity | High | Current non-Withdrawn records with `mw_energy` or `mw_mfo` empty |
| QA_004 | Null_Fuel_Type | High | Current records with no `technology` |
| QA_007 | Negative_Values | High | Current records with negative values in `mw_energy`, `mw_mfo`, or `voltage` |
| QA_008 | Duplicate_Queue_ID | High | Same `queue_id` appears in more than one current record |
| QA_005 | Null_Location_Data | Medium | Current non-Withdrawn records with no `state` or `county` |
| QA_006 | Missing_Interconnection | Medium | Current non-Withdrawn records with no `poi` |
| QA_011 | Fuel_Type_Mismatch | Medium | For the same `queue_id`, `technology` changed compared to the most recent historical record |
| QA_012 | COD_Inconsistency | Medium | Status is `Active` but `expected_cod` is a date in the past |
| QA_013 | COD_Empty | Medium | Status is `Engineering and Procurement`, `Under Construction`, or `Active` but `expected_cod` is empty |
| QA_009 | Developer_Changed | Low | For the same `queue_id`, `developer` changed compared to the most recent historical record |

---

## Deliverables

### 1. `qa_validator.py` (required)

Complete the implementation in the provided stub. The script must:

- Read `data/pjm_projects.csv`
- Apply all 13 rules above
- Write `qa_report.csv` with columns: `rule_id`, `rule_name`, `severity`, `project_id`, `queue_id`, `error_message`

Run it with:
```bash
python qa_validator.py
```

### 2. `tests/test_qa_validator.py` (required)

Write at least **5 unit tests**. Tests must be runnable with:
```bash
pytest
```

Cover the rules you consider most critical. Tests should use small, hand-crafted datasets
— not the full CSV.

### 3. `dags/pjm_qa_dag.py` (bonus)

Wrap the validator in an Airflow DAG:

- Uses `PythonOperator` to call the validator
- Daily schedule
- 3 retries with a 5-minute delay
- `catchup=False`

---

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Evaluation Criteria

| Area | What we look at |
|------|----------------|
| Correctness | Does it catch all violations in the dataset? |
| Code quality | Clean, readable Python — no hardcoded magic values |
| Tests | Meaningful assertions, not just "function runs without error" |
| Bonus DAG | Proper `default_args`, schedule, no hardcoded paths |
