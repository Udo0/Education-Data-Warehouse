# Education Data Warehouse

**Academic data engineering & business intelligence project | Python · pandas · SQLite · SQL · Matplotlib**

A reproducible education analytics pipeline that integrates assessment CSV records with a JSON academic catalog, validates and cleans input data, builds a dimensional warehouse, and answers analytical questions using SQL-based OLAP operations.

This is collaborative Business Information Systems coursework. The public repository preserves the academic notebook and organizes its implementation into a modular Python pipeline, SQL schema, analytical exports, automated tests and documentation. Abdelrahman Yasser maintains this portfolio repository.

## Results

| Data quality & coverage | Result |
| --- | ---: |
| Raw assessment rows | 2,404 |
| Duplicate rows removed | 1 |
| Invalid rows rejected | 3 |
| Missing attendance values imputed | 1 |
| Valid fact rows loaded | 2,400 |
| Student dimension | 200 synthetic students |
| Course dimension | 6 courses |
| Term dimension | 4 academic terms |
| Mean assessment score | 71.92 / 100 |
| Mean attendance | 73.16 / 100 |
| Pass rate (score ≥ 60) | 76.33% |

The educational records are synthetic; the values are demonstration results, not conclusions about real students.

## Architecture

```mermaid
flowchart LR
    A[Assessments CSV] --> E[Python ETL]
    B[Academic catalog JSON] --> E
    E --> V[Deduplicate, validate and impute]
    V --> W[SQLite star schema]
    V --> R[Rejected-row report]
    W --> O[SQL OLAP queries]
    O --> C[CSV summaries and charts]
```

### Dimensional model

```mermaid
erDiagram
    DIM_STUDENT ||--o{ FACT_ASSESSMENT : identifies
    DIM_COURSE ||--o{ FACT_ASSESSMENT : describes
    DIM_TERM ||--o{ FACT_ASSESSMENT : dates
    DIM_STUDENT {
        int student_id PK
        string department
        int level
    }
    DIM_COURSE {
        int course_id PK
        string course_name
        string category
    }
    DIM_TERM {
        int term_id PK
        string academic_year
        string semester
    }
    FACT_ASSESSMENT {
        int record_id PK
        int student_id FK
        int course_id FK
        int term_id FK
        number score
        number attendance
        int passed
    }
```

**Grain:** one assessment per student, course and academic term. The warehouse enforces primary keys, foreign keys, score and attendance ranges, and composite uniqueness. The design is a star schema, not a snowflake schema.

## OLAP analysis

| Operation | Analysis | Result |
| --- | --- | --- |
| Roll-up | Group assessments by academic year | [CSV](reports/roll_up.csv) · [Chart](reports/roll_up.png) |
| Drill-down | Break years into Fall and Spring semesters | [CSV](reports/drill_down.csv) · [Chart](reports/drill_down.png) |
| Slice | Filter to Technology courses and group by department | [CSV](reports/slice.csv) · [Chart](reports/slice.png) |
| Dice | Select BIS and Computer Science, Business and Technology, in 2025/2026 | [CSV](reports/dice.csv) · [Chart](reports/dice.png) |

![Drill-down: academic performance by year and semester](reports/drill_down.png)

![Dice: academic performance by selected department and category](reports/dice.png)

Sample findings:
- The two academic years each contain 1,200 assessment records, with mean scores of 71.95 and 71.89.
- In the displayed Technology slice, Business Administration has the highest average score (72.62), while BIS averages 70.77.
- The dice query demonstrates how multiple dimension filters reveal differences between selected department/category groups.

## Repository structure

```text
Education-Data-Warehouse/
├── data/raw/                Synthetic CSV and JSON source data
├── notebooks/               Original Google Colab academic notebook
├── src/education_warehouse/ ETL, warehouse, analytics and command-line pipeline
├── sql/                     Schema and four OLAP queries
├── warehouse/               Rebuilt, validated SQLite database
├── reports/                 Aggregated result CSVs, summary and charts
├── tests/                   Data quality, integrity and reproducibility tests
├── .github/workflows/        Automated Python checks
└── requirements.txt
```

## Run locally

Use Python 3.12 or a compatible environment. From the repository root:

```bash
python -m venv .venv
# Activate the virtual environment for your shell.
python -m pip install -r requirements.txt
python -m src.education_warehouse --output-dir outputs
python -m unittest discover -s tests -v
```

On Windows PowerShell, activate using `./.venv/Scripts/Activate.ps1`. On bash, use `source .venv/bin/activate`.

The pipeline writes a new SQLite warehouse, rejected rows, clean table exports, OLAP results, summary and visualizations to the ignored `outputs/` directory. It does not overwrite source data or the checked-in sample database. Use `--no-charts` when only data outputs are needed.

Alternatively, open [the original Colab notebook](notebooks/Education_Colab.ipynb) in Google Colab and upload the two files in `data/raw/` at its upload prompt. The modular local pipeline is recommended for reproducible testing.

## Validation and privacy

- Three automated tests cover the cleaning baseline, database integrity, OLAP results and reproducibility of the published sample database.
- All four regenerated database tables were compared row-by-row with the original academic SQLite database and matched exactly.
- Raw sample inputs contain synthetic numeric student IDs, departments, levels, course/term IDs, scores and attendance, without names, contact details, university identifiers or real student records.
- Only aggregate reporting outputs and synthetic data are included. Do not use actual student records in a public repository.

## Skills demonstrated

CSV/JSON ingestion · data quality · pandas · ETL · dimensional modeling · SQL analytics · SQLite integrity constraints · roll-up/drill-down/slice/dice · Matplotlib · reproducible pipelines · automated testing.

[GitHub Portfolio — Abdelrahman Yasser](https://github.com/Udo0)
