SELECT EXTRACT(MONTH FROM incident_timestamp)::INT AS month, COUNT(*) AS crime_count
FROM chicago_crimes
WHERE incident_timestamp IS NOT NULL
GROUP BY month
ORDER BY month;
