SELECT community_area, COUNT(*) AS crime_count
FROM chicago_crimes
WHERE community_area IS NOT NULL
GROUP BY community_area
ORDER BY crime_count DESC
LIMIT 10;
