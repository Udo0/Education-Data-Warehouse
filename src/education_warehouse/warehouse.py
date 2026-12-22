"""SQLite star-schema construction and integrity validation."""

import os
from pathlib import Path
import sqlite3
import tempfile

SQL_DIR = Path(__file__).resolve().parents[2] / "sql"


def build_warehouse(tables, destination: Path):
    """Build a fresh validated warehouse, then atomically replace the output."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    handle, temp_name = tempfile.mkstemp(suffix=".sqlite", dir=destination.parent)
    os.close(handle)
    temp_path = Path(temp_name)

    try:
        con = sqlite3.connect(temp_path)
        try:
            con.execute("PRAGMA foreign_keys = ON")
            con.executescript((SQL_DIR / "schema.sql").read_text(encoding="utf-8"))
            for name, frame in tables.items():
                frame.to_sql(name, con, if_exists="append", index=False)
            if con.execute("PRAGMA foreign_key_check").fetchall():
                raise ValueError("Foreign key validation failed.")
            if con.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                raise ValueError("SQLite integrity check failed.")
            con.commit()
        finally:
            con.close()
        temp_path.replace(destination)
    finally:
        if temp_path.exists():
            temp_path.unlink()
