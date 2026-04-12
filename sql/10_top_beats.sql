SELECT beat, COUNT(*) AS crime_count
FROM chicago_crimes
WHERE beat IS NOT NULL
GROUP BY beat
ORDER BY crime_count DESC
LIMIT 10;
