# Chicago Crimes 实验结果

## 数据导入结果

- 数据源：`archive.zip` → `Crimes_-_2001_to_Present.csv`
- 目标数据库：PostgreSQL `app`
- 目标数据表：`public.chicago_crimes`
- 导入总行数：`7,784,664`
- 年份范围：`2001`–`2023`

## 字段设计

数据表采用“结构化字段 + 原始字段保留”的设计：

- 结构化字段：`crime_id`、`incident_timestamp`、`primary_type`、`arrest`、`district`、`year`、`latitude` 等
- 原始字段：统一以 `raw_` 为前缀，例如 `raw_case_number`、`raw_date`、`raw_primary_type`

这样既方便 SQL 查询，也保留了和原始 CSV 的逐列对应关系，便于实验说明和数据核对。

## SQL 分析结论

1. **总体规模大**：`chicago_crimes` 表总计 `7,784,664` 行，适合做大数据量关系型数据库实验。
2. **盗窃案件最多**：`THEFT` 达 `1,642,148` 起，是最主要的犯罪类型。
3. **暴力与破坏类案件也很多**：`BATTERY` 为 `1,422,913` 起，`CRIMINAL DAMAGE` 为 `887,266` 起。
4. **长期趋势总体下降**：2001 年 `485,878` 起，到 2019 年降至 `261,245` 起，显示总体案件量呈长期回落趋势。
5. **2020–2021 年进一步下探**：分别为 `212,092` 与 `208,571` 起，波动幅度明显。
6. **2023 年不是完整年份**：仅 `73,140` 起，不能和完整年份直接比较。
7. **夏季高发**：7 月 `717,118` 起、8 月 `710,301` 起，为全年最活跃月份。
8. **周五最高，周日最低**：周五为 `1,169,913` 起，周日为 `1,058,672` 起。
9. **中午和夜间偏高**：12 点 `446,899` 起、0 点 `444,272` 起，19–22 点也持续处于高位。
10. **逮捕率最高的类型高度集中**：`PROSTITUTION`、`NARCOTICS`、`GAMBLING` 逮捕率均接近 100%。
11. **家庭相关案件占比约 13.83%**：`Domestic` 为 `1,076,294` 起，`Non-domestic` 为 `6,708,370` 起。
12. **街道和居住场景最常见**：`STREET` 为 `2,026,828` 起，`RESIDENCE` 为 `1,305,843` 起，`APARTMENT` 为 `879,342` 起。
13. **空间分布不均匀**：高发 `community_area` 包括 25、8、43 等，高发 `beat` 包括 421、423、1834 等，显示明显空间聚集现象。

## 输出产物

- 查询结果：`reports/*.csv`、`reports/*.json`
- 自动摘要：`analysis/analysis_summary.md`
- 图表输出：`plots/*.png`
- 静态展示页：`site/index.html`

## 部署说明

本项目已经准备好静态站点，可通过以下方式本地启动：

```bash
python -m http.server 8000 -d site
```

如果要绑定 `crimes.zaixi.dev` 这样的 Cloudflare 自定义域名，还需要本机存在 Cloudflare Tunnel 登录凭据（如 `cert.pem`、Tunnel token 或现成 tunnel 配置）。当前环境中尚未发现这些凭据，因此只能完成站点构建，不能直接完成自定义域名发布。
