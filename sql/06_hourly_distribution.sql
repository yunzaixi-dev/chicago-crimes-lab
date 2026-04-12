SELECT EXTRACT(HOUR FROM incident_timestamp)::INT AS hour, COUNT(*) AS crime_count
FROM chicago_crimes
WHERE incident_timestamp IS NOT NULL
GROUP BY hour
ORDER BY hour;
