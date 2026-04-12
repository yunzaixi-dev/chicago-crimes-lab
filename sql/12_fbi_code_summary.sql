SELECT fbi_code, COUNT(*) AS crime_count
FROM chicago_crimes
WHERE fbi_code IS NOT NULL
GROUP BY fbi_code
ORDER BY crime_count DESC
LIMIT 10;
