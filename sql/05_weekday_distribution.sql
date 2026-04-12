SELECT TO_CHAR(incident_timestamp, 'Dy') AS weekday, COUNT(*) AS crime_count
FROM chicago_crimes
WHERE incident_timestamp IS NOT NULL
GROUP BY weekday,
         EXTRACT(ISODOW FROM incident_timestamp)
ORDER BY EXTRACT(ISODOW FROM incident_timestamp);
