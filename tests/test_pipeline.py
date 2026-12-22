from pathlib import Path
import sqlite3
import tempfile
import unittest

import pandas as pd

from src.education_warehouse.__main__ import run_pipeline
from src.education_warehouse.etl import load_and_clean

ROOT = Path(__file__).resolve().parents[1]


class WarehouseTests(unittest.TestCase):
    def test_cleaning_baseline(self):
        tables, rejected, summary = load_and_clean(ROOT / "data/raw")
        self.assertEqual(summary["raw"], 2404)
        self.assertEqual(summary["duplicates"], 1)
        self.assertEqual(summary["rejected"], 3)
        self.assertEqual(summary["imputed"], 1)
        self.assertEqual(summary["valid"], 2400)
        self.assertEqual(len(rejected), 3)
        fact = tables["fact_assessment"]
        self.assertFalse(fact.isna().any().any())
        self.assertFalse(fact.duplicated(["student_id", "course_id", "term_id"]).any())
        self.assertTrue((fact.passed == (fact.score >= 60).astype(int)).all())

    def test_sqlite_and_olap_pipeline(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            summary = run_pipeline(ROOT / "data/raw", out, charts=False)
            con = sqlite3.connect(out / "education.sqlite")
            try:
                self.assertEqual(con.execute("PRAGMA integrity_check").fetchone(), ("ok",))
                self.assertEqual(con.execute("PRAGMA foreign_key_check").fetchall(), [])
                metrics = con.execute(
                    "SELECT COUNT(*), ROUND(AVG(score),2), "
                    "ROUND(AVG(attendance),2), ROUND(100.0*AVG(passed),2) FROM fact_assessment"
                ).fetchone()
                self.assertEqual(metrics, (2400, 71.92, 73.16, 76.33))
                self.assertEqual(summary["pass_rate"], metrics[3])
            finally:
                con.close()
            roll_up = pd.read_csv(out / "roll_up.csv")
            drill = pd.read_csv(out / "drill_down.csv")
            sliced = pd.read_csv(out / "slice.csv")
            diced = pd.read_csv(out / "dice.csv")
            self.assertEqual(roll_up.assessments.sum(), 2400)
            self.assertEqual(drill.assessments.sum(), 2400)
            self.assertEqual(len(roll_up), 2)
            self.assertEqual(len(drill), 4)
            self.assertEqual(len(sliced), 3)
            self.assertEqual(len(diced), 4)

    def test_published_database_matches_source_pipeline(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            run_pipeline(ROOT / "data/raw", out, charts=False)
            for database in (out / "education.sqlite", ROOT / "warehouse/education.sqlite"):
                self.assertTrue(database.is_file())
            with sqlite3.connect(out / "education.sqlite") as generated, sqlite3.connect(
                ROOT / "warehouse/education.sqlite"
            ) as published:
                for name, key in (
                    ("dim_student", "student_id"), ("dim_course", "course_id"),
                    ("dim_term", "term_id"), ("fact_assessment", "record_id")
                ):
                    query = f"SELECT * FROM {name} ORDER BY {key}"
                    self.assertEqual(generated.execute(query).fetchall(), published.execute(query).fetchall())


if __name__ == "__main__":
    unittest.main()
