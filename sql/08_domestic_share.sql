SELECT CASE WHEN domestic THEN '家庭相关' ELSE '非家庭相关' END AS category,
       COUNT(*) AS case_count
FROM chicago_crimes
GROUP BY category
ORDER BY case_count DESC;
