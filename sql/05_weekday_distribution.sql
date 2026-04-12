SELECT CASE EXTRACT(ISODOW FROM incident_timestamp)
           WHEN 1 THEN '周一'
           WHEN 2 THEN '周二'
           WHEN 3 THEN '周三'
           WHEN 4 THEN '周四'
           WHEN 5 THEN '周五'
           WHEN 6 THEN '周六'
           WHEN 7 THEN '周日'
       END AS weekday,
       COUNT(*) AS crime_count
FROM chicago_crimes
WHERE incident_timestamp IS NOT NULL
GROUP BY EXTRACT(ISODOW FROM incident_timestamp)
ORDER BY EXTRACT(ISODOW FROM incident_timestamp);
