PRAGMA foreign_keys = ON;

CREATE TABLE dim_student (
    student_id INTEGER PRIMARY KEY,
    department TEXT NOT NULL,
    level INTEGER NOT NULL
);

CREATE TABLE dim_course (
    course_id INTEGER PRIMARY KEY,
    course_name TEXT NOT NULL,
    category TEXT NOT NULL
);

CREATE TABLE dim_term (
    term_id INTEGER PRIMARY KEY,
    academic_year TEXT NOT NULL,
    semester TEXT NOT NULL
);

CREATE TABLE fact_assessment (
    record_id INTEGER PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES dim_student(student_id),
    course_id INTEGER NOT NULL REFERENCES dim_course(course_id),
    term_id INTEGER NOT NULL REFERENCES dim_term(term_id),
    score REAL NOT NULL CHECK (score BETWEEN 0 AND 100),
    attendance REAL NOT NULL CHECK (attendance BETWEEN 0 AND 100),
    passed INTEGER NOT NULL CHECK (passed IN (0, 1)),
    UNIQUE (student_id, course_id, term_id)
);
