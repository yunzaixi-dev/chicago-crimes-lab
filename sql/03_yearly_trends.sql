SELECT year, COUNT(*) AS crime_count
FROM chicago_crimes
WHERE year IS NOT NULL
GROUP BY year
ORDER BY year;
