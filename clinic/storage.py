"""Reading raw CSV data and writing clean outputs (Module 8 skills)."""

import csv
import json
from pathlib import Path

from clinic.models import Patient
from clinic.validators import InvalidRecordError


def load_patients(csv_path: Path) -> tuple[list[Patient], list[str]]:
    """Read the raw CSV and return (clean_patients, error_messages).

    Rules:
    - A bad row must NEVER crash the program: catch InvalidRecordError,
      append "line <n>: <message>" to errors, and continue.
    - Skip duplicate patient_ids (keep the first; log the duplicate).
    """

    patients: list[Patient] = []
    errors: list[str] = []
    seen_ids: set[str] = set()

    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for line_number, row in enumerate(reader, start=2):
            try:
                patient = Patient.from_csv_row(row)

                if patient.patient_id in seen_ids:
                    errors.append(
                        f"line {line_number}: duplicate patient id "
                        f"{patient.patient_id}"
                    )
                    continue

                seen_ids.add(patient.patient_id)
                patients.append(patient)

            except InvalidRecordError as e:
                errors.append(f"line {line_number}: {e}")

    return patients, errors


def write_clean_json(
    patients: list[Patient],
    out_path: Path
) -> None:
    """Save the validated records as human-readable JSON."""

    out_path.parent.mkdir(exist_ok=True)

    with out_path.open("w", encoding="utf-8") as f:
        json.dump(
            [p.to_dict() for p in patients],
            f,
            indent=2
        )


def write_summary(
    patients: list[Patient],
    errors: list[str],
    out_path: Path
) -> dict:
    """Compute the business summary, save it as JSON, and return it."""

    revenue_by_department = {}

    for patient in patients:
        department = patient.department

        revenue_by_department[department] = (
            revenue_by_department.get(department, 0)
            + patient.consultation_fee
        )

    revenue_by_department = {
        department: round(revenue, 2)
        for department, revenue in revenue_by_department.items()
    }

    summary = {
        "valid_records": len(patients),
        "rejected_rows": len(errors),
        "total_revenue": round(
            sum(p.consultation_fee for p in patients),
            2
        ),
        "revenue_by_department": revenue_by_department
    }

    out_path.parent.mkdir(exist_ok=True)

    with out_path.open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    return summary