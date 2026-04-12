SELECT primary_type, COUNT(*) AS crime_count
FROM chicago_crimes
WHERE primary_type IS NOT NULL
GROUP BY primary_type
ORDER BY crime_count DESC
LIMIT 10;
