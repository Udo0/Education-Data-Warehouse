-- name: roll_up
SELECT t.academic_year,
       COUNT(*) AS assessments,
       ROUND(AVG(f.score), 2) AS avg_score,
       ROUND(100.0 * AVG(f.passed), 2) AS pass_rate
FROM fact_assessment AS f
JOIN dim_term AS t USING (term_id)
GROUP BY t.academic_year
ORDER BY t.academic_year;

-- name: drill_down
SELECT t.academic_year, t.semester,
       COUNT(*) AS assessments,
       ROUND(AVG(f.score), 2) AS avg_score,
       ROUND(100.0 * AVG(f.passed), 2) AS pass_rate
FROM fact_assessment AS f
JOIN dim_term AS t USING (term_id)
GROUP BY t.academic_year, t.semester
ORDER BY t.academic_year, CASE t.semester WHEN 'Fall' THEN 1 ELSE 2 END;

-- name: slice
SELECT s.department,
       COUNT(*) AS assessments,
       ROUND(AVG(f.score), 2) AS avg_score,
       ROUND(100.0 * AVG(f.passed), 2) AS pass_rate
FROM fact_assessment AS f
JOIN dim_student AS s USING (student_id)
JOIN dim_course AS c USING (course_id)
WHERE c.category = 'Technology'
GROUP BY s.department
ORDER BY s.department;

-- name: dice
SELECT s.department, c.category,
       COUNT(*) AS assessments,
       ROUND(AVG(f.score), 2) AS avg_score,
       ROUND(100.0 * AVG(f.passed), 2) AS pass_rate
FROM fact_assessment AS f
JOIN dim_student AS s USING (student_id)
JOIN dim_course AS c USING (course_id)
JOIN dim_term AS t USING (term_id)
WHERE s.department IN ('BIS', 'Computer Science')
  AND c.category IN ('Technology', 'Business')
  AND t.academic_year = '2025/2026'
GROUP BY s.department, c.category
ORDER BY s.department, c.category;
