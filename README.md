# Chicago Crimes Lab

这是一个面向 **PostgreSQL + Python** 的芝加哥犯罪数据分析实验仓库，默认围绕 `archive.zip` 中的 Chicago Crimes CSV 数据展开，可直接用于数据库应用实践作业。

## 实验目标

本实验完成以下内容：

1. 理解 Chicago Crime Dataset 的字段结构与数据类型。
2. 将 CSV 数据导入 PostgreSQL 中的 `chicago_crimes` 表。
3. 使用不少于 10 条 SQL 进行统计分析。
4. 使用 Python 自动导出结果并绘制柱状图、折线图、饼图。
5. 生成实验分析摘要，便于整理提交报告。

## 目录说明

- `src/chicago_crimes_lab/`：Python 源码包
- `sql/`：分析 SQL 文件（当前提供 12 个查询）
- `scripts/`：可直接运行的脚本入口
- `reports/`：导出的 CSV / JSON 结果
- `plots/`：图表输出目录
- `analysis/`：实验分析笔记、自动生成的分析摘要
- `site/`：静态展示页，可直接用于本地 HTTP 服务或反向代理部署

## 默认数据库连接

- Host: `localhost`
- Port: `5432`
- Database: `app`
- User: `postgres`
- Password: `postgres`
- Table: `chicago_crimes`

等价 DSN：

```text
postgresql://postgres:postgres@localhost:5432/app
```

## 快速开始

### 1. 创建 Python 环境并安装依赖

```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e .
```

### 2. 准备 PostgreSQL

确保本机 PostgreSQL 已启动，并且存在数据库 `app`，账号密码为 `postgres / postgres`。

如果需要手动创建：

```bash
createdb -h localhost -p 5432 -U postgres app
```

### 3. 导入数据

将 `archive.zip` 中的 CSV 直接导入 PostgreSQL：

```bash
python scripts/import_data.py --archive archive.zip
```

导入脚本会：

- 从 zip 包中读取 CSV
- 创建结构化字段，例如 `crime_id`、`incident_timestamp`、`primary_type`、`arrest`、`district`、`year`
- 同时保留一份基于原始 CSV 表头的文本列，便于核对原始数据
- 通过批量写入方式将数据导入 PostgreSQL

### 4. 执行分析 SQL 并导出结果

```bash
python scripts/export_results.py
```

该脚本会遍历 `sql/` 下的查询文件，并为每个查询输出：

- `reports/*.csv`
- `reports/*.json`
- `analysis/analysis_summary.md`

### 5. 生成图表

```bash
python scripts/make_plots.py
```

默认会读取 `reports/` 中的结果文件，并在 `plots/` 里生成图表。趋势类查询优先生成折线图，占比类优先生成饼图，其余默认柱状图。

## 数据字段说明

数据集原始 CSV 包含以下核心字段：

- `ID`：案件唯一标识
- `Case Number`：案件编号
- `Date`：案件发生时间
- `Block`：街区位置
- `IUCR`：Illinois Uniform Crime Reporting 编码
- `Primary Type`：主犯罪类型
- `Description`：更细粒度描述
- `Location Description`：地点类型
- `Arrest`：是否逮捕
- `Domestic`：是否与家庭暴力相关
- `Beat` / `District` / `Ward` / `Community Area`：区域维度字段
- `FBI Code`：FBI 分类编码
- `X Coordinate` / `Y Coordinate` / `Latitude` / `Longitude`：地理坐标信息
- `Year`：案件年份
- `Updated On`：记录更新时间
- `Location`：字符串形式的经纬度坐标

本项目在数据库中建立了这些字段的结构化映射，便于 SQL 统计。

## 已提供的 SQL 分析主题

当前仓库已经提供并建议至少完成以下分析：

1. 总犯罪数量
2. 犯罪主类型 Top 10
3. 年度犯罪趋势
4. 月度犯罪趋势
5. 一周七天分布
6. 24 小时分布
7. 不同犯罪类型逮捕率
8. 家庭暴力案件占比
9. 社区区域犯罪 Top 10
10. 警区 Beat 犯罪 Top 10
11. 高频案发地点
12. FBI Code 分布

## 建议报告结构

可以将提交报告写成以下结构：

1. 实验目的
2. 数据集说明
3. 数据库表结构设计
4. 数据导入实现
5. SQL 分析过程与结果
6. 可视化展示
7. 结论总结

## 推荐实验流程

1. 先运行 `scripts/import_data.py`
2. 再运行 `scripts/export_results.py`
3. 最后运行 `scripts/make_plots.py`
4. 需要补充分析时，直接在 `sql/` 里新增查询文件即可

## 本次实验实际结果摘要

本地已经成功将 `archive.zip` 中的 Chicago Crimes CSV 全量导入 PostgreSQL，当前表 `chicago_crimes` 共导入 **7,784,664** 条记录，年份覆盖 **2001–2023**。

基于 SQL 导出的核心观察如下：

1. 数据总体规模较大，说明该数据集适合演示真实场景下的大表导入、索引设计与聚合分析。
2. 犯罪数量最高的主类型是 **THEFT**，达到 **1,642,148** 起，说明盗窃类案件在城市治安中占比最高。
3. 第二和第三位分别是 **BATTERY**（1,422,913）与 **CRIMINAL DAMAGE**（887,266），暴力冲突与财产破坏同样是高频问题。
4. 从年度趋势看，2001–2019 年总体呈下降趋势，早期每年约 48 万起，2019 年降至 **261,245** 起，说明长期治理可能取得一定效果。
5. 2020–2021 年案件量进一步下降至 21 万左右，可能与社会活动减少、统计口径变化或公共事件影响有关。
6. 2023 年数据仅 **73,140** 起，明显低于完整年份，应视为**未完整采样年份**，分析时不能直接与完整年份横向比较。
7. 从月份分布看，**7 月**案件量最高（717,118），**8 月**次之（710,301），夏季明显高于冬季，说明温暖月份更容易出现高发态势。
8. 从星期分布看，**周五**案件量最高（1,169,913），**周日**最低（1,058,672），工作周后段与周末交界处更值得重点关注。
9. 从小时分布看，**12 点**、**0 点**、**19–22 点**附近案件量较高，说明中午与夜间是相对高发时段，而凌晨 4–6 点最低。
10. 逮捕率最高的犯罪类型包括 **PROSTITUTION**、**NARCOTICS**、**GAMBLING** 等，逮捕率均接近或超过 99%，说明此类案件执法指向性较强。
11. 家庭相关案件共有 **1,076,294** 起，约占总量 **13.83%**，虽然不是主体，但占比不低，值得单独作为治理专题。
12. 高频案发地点以 **STREET**、**RESIDENCE**、**APARTMENT**、**SIDEWALK** 为主，表明公共道路和居住场景是最需要重点关注的空间类型。
13. 犯罪高发社区区域和 Beat 分布并不均匀，说明城市内部存在明显的空间聚集性，适合进一步做热区治理或资源调度分析。

## 静态页面展示

本项目额外提供 `site/index.html`，用于展示实验说明、分析结论和生成图表。

本地可直接运行：

```bash
python -m http.server 8000 -d site
```

随后访问：

```text
http://127.0.0.1:8000
```

## 说明

- 结果文件属于派生产物，默认不纳入版本控制
- `archive.zip` 体积较大，建议仅本地保留原始数据，必要时在远程仓库通过 release、网盘或 Kaggle 链接说明来源
- Cloudflare Tunnel 要绑定到 `*.zaixi.dev` 这类自定义域名，必须先具备对应 Cloudflare 账户的 tunnel 登录凭据或 token；如果本机没有这些凭据，就只能先完成本地静态站点，无法直接把自定义域名绑定上线
