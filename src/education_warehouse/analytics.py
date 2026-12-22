"""OLAP query execution and reproducible result exports."""

from pathlib import Path
import re
import sqlite3
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .warehouse import SQL_DIR


def query_definitions():
    text = (SQL_DIR / "olap_queries.sql").read_text(encoding="utf-8")
    chunks = re.split(r"^-- name: (\w+)\s*$", text, flags=re.MULTILINE)
    return {chunks[i]: chunks[i + 1].strip() for i in range(1, len(chunks), 2)}


def create_chart(result, name, destination):
    labels = result.iloc[:, :result.columns.get_loc("assessments")].astype(str).agg(" / ".join, axis=1)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.bar(labels, result.avg_score, color="#247b91")
    ax.bar_label(bars, fmt="%.2f", padding=3)
    ax.set_ylim(0, 105)
    ax.set_ylabel("Average score (out of 100)")
    ax.set_title(f"{name.replace('_', ' ').title()} | Academic performance")
    ax.tick_params(axis="x", labelrotation=12)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(destination, dpi=130, bbox_inches="tight")
    plt.close(fig)


def export_reports(database: Path, output_dir: Path, summary: dict, charts=True):
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    con = sqlite3.connect(database)
    try:
        for name, query in query_definitions().items():
            result = pd.read_sql_query(query, con)
            result.to_csv(output_dir / f"{name}.csv", index=False)
            if charts:
                create_chart(result, name, output_dir / f"{name}.png")
    finally:
        con.close()
