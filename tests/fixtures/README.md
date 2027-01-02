# Test Fixtures

This directory contains test fixture data files for the Global Heat Flow Database (GHFDB) testing infrastructure. These fixtures support unit, integration, and contract testing across the codebase.

## Overview

Test fixtures are divided into two categories:

1. **Excel Fixtures** (`.xlsx`): GHFDB-formatted spreadsheet data for import/export testing
2. **JSON Fixtures** (`.json`): Django model fixtures representing database states

## Excel Fixtures

### official_upload_template.xlsx

**Purpose**: The upload template as the portal reads it (revision 2026.03), so a further change to the
published template shows up as a test failure rather than a silent mismatch.

It is the published template with its two misspelled column names corrected. The tests in
`tests/test_ghfdb/test_constants.py` compare its header row with `UPLOAD_TEMPLATE_HEADER_ROW`, and
the import is tested against it. The guide to importing data describes the template and the
corrections.

### minimal_ghfdb_import.xlsx, invalid_ghfdb_import.xlsx and round_trip_reference.xlsx

No test reads these three workbooks. Removing them is part of
[#254](https://github.com/ihfc-iugg/ghfdb-portal/issues/254).

---

## JSON Fixtures

### review_submission_dataset.json

**Purpose**: Represents a dataset submission in "pending review" state

**Contents**:
- **Project** (pk=100): "Test Review Project"
  - Status: Active (1)
  - Visibility: Public (1)
  
- **Dataset** (pk=100): "Test Submission - Pending Review"
  - Visibility: Private (0) - not yet published
  - Submitted: 2025-07-10
  - Collection period: 2025-01-15 to 2025-03-20
  
- **Dataset Descriptions**:
  - Abstract: Summary of test dataset purpose
  - Methods: Description of data collection methodology
  
- **Dataset Dates**:
  - Submitted: 2025-07-10
  - CollectionStart: 2025-01-15
  - CollectionEnd: 2025-03-20

**Workflow State**: Dataset awaiting admin/reviewer approval

**Usage**:
```python
from django.core.management import call_command

# Load fixture
call_command("loaddata", "review_submission_dataset.json")

# Verify state
dataset = Dataset.objects.get(pk=100)
assert dataset.visibility == 0  # Private
assert not hasattr(dataset, "review")  # No review yet
```

**Test Files**: 
- `tests/test_review/test_submission_workflow.py` (to be created)
- `tests/test_review/test_dataset_states.py` (to be created)

---

### admin_approval_dataset.json

**Purpose**: Represents a dataset that has been reviewed and approved for publication

**Contents**:
- **Project** (pk=200): "Test Approved Project"
  - Status: Completed (3)
  - Visibility: Public (1)
  
- **Dataset** (pk=200): "Test Dataset - Approved and Published"
  - Visibility: Public (1) - published
  - Submitted: 2025-06-01
  - Published: 2025-06-15
  - Collection period: 2024-09-01 to 2024-11-30
  
- **Dataset Descriptions**:
  - Abstract: Approved dataset summary
  - Methods: QA/QC methodology details
  - TechnicalInfo: GHFDB format version and metadata standards
  
- **Dataset Dates**:
  - Submitted: 2025-06-01
  - Available: 2025-06-15 (publication date)
  - CollectionStart: 2024-09-01
  - CollectionEnd: 2024-11-30
  
- **Review** (pk=200):
  - Status: Complete (2)
  - Start date: 2025-06-05
  - End date: 2025-06-15
  - Comment: "Dataset reviewed and approved. All quality checks passed..."

**Workflow State**: Complete review lifecycle - submitted → reviewed → approved → published

**Usage**:
```python
# Load fixture
call_command("loaddata", "admin_approval_dataset.json")

# Verify state
dataset = Dataset.objects.get(pk=200)
assert dataset.visibility == 1  # Public
assert dataset.review.status == 2  # Complete
assert dataset.review.end_date == datetime(2025, 6, 15).date()
```

**Test Files**: 
- `tests/test_review/test_approval_workflow.py` (to be created)
- `tests/test_review/test_review_model.py` (to be created)

---

## The fixture files

Every fixture is committed to the repository, and the committed file is the
reference. Edit it directly when it needs to change.

Excel (`.xlsx`) fixtures:
- `official_upload_template.xlsx`

Django JSON fixtures:
- `review_submission_dataset.json`
- `admin_approval_dataset.json`

---

## Fixture Loading in Tests

Fixtures are loaded using pytest fixtures defined in `tests/conftest.py`:

```python
# Django JSON fixture loading
@pytest.fixture
def review_submission_dataset(django_db_blocker):
    """Load review submission workflow fixture."""
    with django_db_blocker.unblock():
        call_command("loaddata", "review_submission_dataset.json")
    return Dataset.objects.get(pk=100)


@pytest.fixture
def admin_approval_dataset(django_db_blocker):
    """Load approved dataset with review fixture."""
    with django_db_blocker.unblock():
        call_command("loaddata", "admin_approval_dataset.json")
    return Dataset.objects.get(pk=200)
```

---

## Data Provenance

All test fixtures are synthetic data created specifically for testing purposes. They do not represent real scientific measurements or published research.

**Key Characteristics**:
- **Realistic but fictional**: Data values are plausible for their geographic locations but are not actual measurements
- **Controlled test cases**: Designed to exercise specific code paths and edge cases
- **Geographic diversity**: Spans multiple continents and environments to test internationalization
- **Quality indicators**: Includes examples of high-quality and lower-quality data for QA testing
- **Completeness levels**: Ranges from minimal mandatory fields to comprehensive optional fields

**References**:
- GHFDB template structure: Fuchs et al. (2021, 2023)
- Field definitions: `docs/ghfdb_fields.md`
- Validation rules: `project/ghfdb/resources.py`

---

## Maintenance Guidelines

### When to Update Fixtures

1. **Schema changes**: If GHFDB template columns are added/removed/renamed
2. **New validation rules**: Add corresponding invalid test cases
3. **New controlled vocabularies**: Include examples in round-trip fixture
4. **Workflow changes**: Update JSON fixtures to reflect new dataset/review states

### Fixture Versioning

Fixtures should be versioned alongside the GHFDB template version they represent:
- Current fixtures: **GHFDB v2.0** (as of 2025-01-01)
- Tracked in git to ensure test reproducibility
- Document breaking changes in this README

---

## Related Documentation

- [Test Organization Guide](../README.md)
- [GHFDB Field Mapping](../../docs/ghfdb_fields.md)
- [Testing Standards Guide](../../docs/guides/testing-standards.md)
- [Contributing](../../docs/development/contributing/index.md)
