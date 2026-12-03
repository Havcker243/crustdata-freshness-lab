"""Default record schemas used by the simulator.

Change intervals are illustrative, matching the examples in the project brief:
company names change rarely, employee counts periodically, open jobs often.
"""

from __future__ import annotations

from .models import FieldSpec, RecordSchema, RecordType

DAY = 24 * 3600

COMPANY_SCHEMA = RecordSchema(
    record_type=RecordType.COMPANY,
    fields=(
        FieldSpec("name", mean_change_interval_s=90 * DAY),
        FieldSpec("employee_count", mean_change_interval_s=30 * DAY),
        FieldSpec("open_jobs", mean_change_interval_s=1 * DAY),
    ),
)

PERSON_SCHEMA = RecordSchema(
    record_type=RecordType.PERSON,
    fields=(
        FieldSpec("full_name", mean_change_interval_s=365 * DAY),
        FieldSpec("current_title", mean_change_interval_s=180 * DAY),
        FieldSpec("current_company", mean_change_interval_s=365 * DAY),
    ),
)

DEFAULT_SCHEMAS: dict[RecordType, RecordSchema] = {
    RecordType.COMPANY: COMPANY_SCHEMA,
    RecordType.PERSON: PERSON_SCHEMA,
}
