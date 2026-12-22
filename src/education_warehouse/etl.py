"""CSV/JSON ingestion, cleansing and dimension/fact preparation."""

from pathlib import Path
import json

import pandas as pd

DIMENSION_FIELDS = {
    "students": ["student_id", "department", "level"],
    "courses": ["course_id", "course_name", "category"],
    "terms": ["term_id", "academic_year", "semester"],
}
FACT_FIELDS = ["record_id", "student_id", "course_id", "term_id", "score", "attendance"]


def load_and_clean(data_dir: Path):
    """Apply the original academic notebook's cleaning and grading rules."""
    raw = pd.read_csv(data_dir / "assessments.csv")
    if set(raw.columns) != set(FACT_FIELDS):
        raise ValueError("Assessment columns do not match the expected schema.")
    raw = raw[FACT_FIELDS]

    catalog = json.loads((data_dir / "academic_catalog.json").read_text(encoding="utf-8"))
    dimensions = {}
    for key, fields in DIMENSION_FIELDS.items():
        frame = pd.DataFrame(catalog[key])
        if set(frame.columns) != set(fields):
            raise ValueError(f"Invalid dimension schema: {key}")
        frame = frame[fields]
        if frame.isna().any().any() or frame[fields[0]].duplicated().any():
            raise ValueError(f"Null values or duplicate IDs in {key}")
        dimensions[key] = frame

    df = raw.drop_duplicates().copy()
    duplicates = len(raw) - len(df)
    for name in ("score", "attendance"):
        df[name] = pd.to_numeric(df[name], errors="coerce")

    valid = (
        df.score.between(0, 100)
        & (df.attendance.between(0, 100) | df.attendance.isna())
        & df.student_id.isin(dimensions["students"].student_id)
        & df.course_id.isin(dimensions["courses"].course_id)
        & df.term_id.isin(dimensions["terms"].term_id)
        & df.record_id.notna()
    )
    rejected = df.loc[~valid].copy()
    df = df.loc[valid].copy()
    missing = int(df.attendance.isna().sum())
    if df.empty or df.attendance.notna().sum() == 0:
        raise ValueError("No usable assessments or attendance values.")
    df["attendance"] = df.attendance.fillna(df.attendance.median())
    df["passed"] = (df.score >= 60).astype(int)

    if df.record_id.duplicated().any() or df.duplicated(
        ["student_id", "course_id", "term_id"]
    ).any():
        raise ValueError("Duplicate keys remain after exact-duplicate removal.")

    tables = {
        "dim_student": dimensions["students"],
        "dim_course": dimensions["courses"],
        "dim_term": dimensions["terms"],
        "fact_assessment": df,
    }
    summary = {
        "raw": len(raw),
        "duplicates": duplicates,
        "rejected": len(rejected),
        "imputed": missing,
        "valid": len(df),
        "students": len(dimensions["students"]),
        "courses": len(dimensions["courses"]),
        "terms": len(dimensions["terms"]),
        "avg_score": round(float(df.score.mean()), 2),
        "avg_attendance": round(float(df.attendance.mean()), 2),
        "pass_rate": round(float(df.passed.mean() * 100), 2),
    }
    return tables, rejected, summary
