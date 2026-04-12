SELECT primary_type,
       COUNT(*) AS total_cases,
       SUM(CASE WHEN arrest THEN 1 ELSE 0 END) AS arrest_cases,
       ROUND(100.0 * SUM(CASE WHEN arrest THEN 1 ELSE 0 END) / COUNT(*), 2) AS arrest_rate_pct
FROM chicago_crimes
WHERE primary_type IS NOT NULL
GROUP BY primary_type
HAVING COUNT(*) >= 1000
ORDER BY arrest_rate_pct DESC, total_cases DESC
LIMIT 10;
