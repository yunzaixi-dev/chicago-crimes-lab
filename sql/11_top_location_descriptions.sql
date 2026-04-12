SELECT location_description, COUNT(*) AS crime_count
FROM chicago_crimes
WHERE location_description IS NOT NULL
GROUP BY location_description
ORDER BY crime_count DESC
LIMIT 10;
