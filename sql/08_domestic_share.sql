SELECT CASE WHEN domestic THEN 'Domestic' ELSE 'Non-domestic' END AS category,
       COUNT(*) AS case_count
FROM chicago_crimes
GROUP BY category
ORDER BY case_count DESC;
