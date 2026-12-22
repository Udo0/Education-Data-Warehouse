"""Run: python -m src.education_warehouse --data-dir data/raw --output-dir outputs"""

import argparse
import json
from pathlib import Path

from .etl import load_and_clean
from .warehouse import build_warehouse
from .analytics import export_reports


def run_pipeline(data_dir: Path, output_dir: Path, charts=True):
    tables, rejected, summary = load_and_clean(data_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    rejected.to_csv(output_dir / "rejected_rows.csv", index=False)
    for name, frame in tables.items():
        frame.to_csv(output_dir / f"{name}.csv", index=False)
    database = output_dir / "education.sqlite"
    build_warehouse(tables, database)
    export_reports(database, output_dir, summary, charts=charts)
    return summary


def main():
    parser = argparse.ArgumentParser(description="Build the education data warehouse and OLAP reports.")
    parser.add_argument("--data-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    parser.add_argument("--no-charts", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run_pipeline(args.data_dir, args.output_dir, charts=not args.no_charts), indent=2))


if __name__ == "__main__":
    main()
