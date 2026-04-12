# Chicago Crimes Lab

这是一个面向 **PostgreSQL + Python + Next.js** 的芝加哥犯罪数据分析实验仓库，默认围绕 `archive.zip` 中的 Chicago Crimes CSV 数据展开，可直接用于数据库应用实践作业，也作为课程交付型数据应用的工作区。

## 实验目标

本实验完成以下内容：

1. 理解 Chicago Crime Dataset 的字段结构与数据类型。
2. 将 CSV 数据导入 PostgreSQL 中的 `chicago_crimes` 表。
3. 使用不少于 10 条 SQL 进行统计分析。
4. 使用 Python 自动导出结果并绘制柱状图、折线图、饼图。
5. 生成实验分析摘要，便于整理提交报告。
6. 通过本地 API 与搜索界面交付分析结果。

## 目录说明

- `src/chicago_crimes_lab/`：Python 源码包（导入、分析、图表、服务层与 API）
- `sql/`：分析 SQL 文件（当前提供 12 个查询）
- `scripts/`：可直接运行的脚本入口
- `Taskfile.yml`：实验级任务编排入口
- `docker-compose.yml` / `docker/`：本地容器化开发入口
- `.env.example`：环境变量示例
- `reports/`：导出的 CSV / JSON 结果
- `plots/`：图表输出目录
- `analysis/`：实验分析笔记、自动生成的分析摘要
- `site/`：静态展示页，可直接用于本地 HTTP 服务或反向代理部署
- `frontend/`：课程交付前端（Next.js + D3）

## 默认数据库连接

- Host: `localhost`
- Port: `5432`
- Database: `app`
- User: `postgres`
- Password: `postgres`
- Table: `chicago_crimes`
- pgAdmin: `http://127.0.0.1:5050`

等价 DSN：

```text
postgresql://postgres:postgres@localhost:5432/app
```

## 新电脑需要安装的开发工具

如果你要在一台全新的电脑上完整跑通这个项目，建议先准备下面这些工具。

### 1. Git

用途：拉取仓库、更新代码、切换分支。

- 推荐：安装最新版稳定版 Git
- 验证命令：`git --version`

### 2. Docker Desktop 或 Docker Engine + Docker Compose

用途：启动本项目依赖的基础服务，包括：

- PostgreSQL
- pgAdmin
- Meilisearch
- Meilisearch UI
- Caddy
- 容器化运行的 API 与 Web

这是本项目最重要的本地依赖之一。如果没有 Docker，你需要自己手动安装并维护数据库、搜索服务和若干辅助组件，整体会麻烦很多。

- Windows / macOS：推荐 Docker Desktop
- Linux：推荐 Docker Engine + Docker Compose Plugin
- 验证命令：`docker --version`
- 验证命令：`docker compose version`

### 3. Node.js 和 npm

用途：安装并构建 `frontend/` 下的 Next.js 前端。

- 推荐：Node.js 20 LTS 或更高版本
- npm 会随 Node.js 一起安装
- 验证命令：`node -v`
- 验证命令：`npm -v`

### 4. Python 3.11+

用途：运行数据导入、分析导出、绘图脚本，以及 Python API。

- 推荐：Python 3.11 或 3.12
- 验证命令：`python --version`

### 5. uv

用途：安装和管理 Python 依赖。这个仓库的标准安装方式是 `task install`，其中 Python 依赖部分走的是 `uv sync`。

- 官方安装文档：`https://docs.astral.sh/uv/`
- 验证命令：`uv --version`

### 6. Task

用途：执行仓库里约定好的任务命令，例如：

- `task install`
- `task db:up`
- `task api:dev`
- `task web:dev`
- `task typecheck`
- `task build`

这个项目已经把常用操作都写进了 `Taskfile.yml`，所以比起手敲长命令，更推荐直接装好 `task`。

- 项目地址：`https://taskfile.dev/`
- 验证命令：`task --version`

### 7. psql（可选，但强烈推荐）

用途：直接连接 PostgreSQL 查表、跑 SQL、排查导入问题。

它不是项目运行必需项，因为你也可以只用 pgAdmin，但如果你需要调试数据库，`psql` 会顺手很多。

- 验证命令：`psql --version`

### 8. 浏览器

用途：访问课程前端、pgAdmin、Meilisearch UI。

- 推荐：最新版 Chrome、Edge 或 Firefox

## 建议安装顺序

在新电脑上，推荐按下面顺序装：

1. Git
2. Docker
3. Node.js
4. Python
5. uv
6. Task
7. psql（可选）

## 安装完成后的最小自检

全部装完后，可以先检查这些命令是否可用：

```bash
git --version
docker --version
docker compose version
node -v
npm -v
python --version
uv --version
task --version
```

如果这些都正常，再继续项目初始化：

```bash
cp .env.example .env
task install
task db:up
```

如果你想一步一步确认服务是否起来了，还可以继续运行：

```bash
task api:dev
task web:dev
```

## 一句话总结

这套项目在新电脑上最核心的开发工具其实只有五类：`Git`、`Docker`、`Node.js`、`Python`、`Task`。其中 `uv` 是 Python 依赖安装的配套工具，`psql` 则是非常值得装的数据库调试工具。

## 快速开始

### 1. 创建 Python 环境并安装依赖

```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e .
```

或者直接使用任务编排：

```bash
task install
```

### 2. 准备 PostgreSQL

确保本机 PostgreSQL 已启动，并且存在数据库 `app`，账号密码为 `postgres / postgres`。

如果需要手动创建：

```bash
createdb -h localhost -p 5432 -U postgres app
```

也可以使用本地 compose：

```bash
cp .env.example .env
task db:up
```

如果你希望通过图形界面查看数据库，也可以同时启动 pgAdmin：

```bash
docker compose up -d postgres pgadmin
```

默认访问地址：

```text
http://127.0.0.1:5050
```

默认登录信息来自 `.env`：

- Email: `CHICAGO_CRIMES_PGADMIN_EMAIL`
- Password: `CHICAGO_CRIMES_PGADMIN_PASSWORD`

在 pgAdmin 中新增服务器时可填写：

- Host: `postgres`（容器内访问 compose 数据库）
- Port: `5432`
- Username: `postgres`
- Password: `postgres`

### 3. 导入数据

将 `archive.zip` 中的 CSV 直接导入 PostgreSQL：

```bash
python scripts/import_data.py --archive archive.zip
task data:import
```

导入脚本会：

- 从 zip 包中读取 CSV
- 创建结构化字段，例如 `crime_id`、`incident_timestamp`、`primary_type`、`arrest`、`district`、`year`
- 同时保留一份基于原始 CSV 表头的文本列，便于核对原始数据
- 通过批量写入方式将数据导入 PostgreSQL

### 4. 执行分析 SQL 并导出结果

```bash
python scripts/export_results.py
task analysis:export
```

该脚本会遍历 `sql/` 下的查询文件，并为每个查询输出：

- `reports/*.csv`
- `reports/*.json`
- `analysis/analysis_summary.md`

### 5. 生成图表

```bash
python scripts/make_plots.py
task analysis:plot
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

## API 与交付层

当前仓库已新增一个最小可运行的 Python API，用于向现代前端与 Meilisearch 搜索页暴露结构化结果。

关键接口包括：

- `GET /healthz`
- `GET /api/v1/dataset/status`
- `GET /api/v1/analyses`
- `GET /api/v1/analyses/{slug}`
- `GET /api/v1/summary`
- `GET /api/v1/search`

本地启动 API：

```bash
task api:dev
```

默认地址：

```text
http://127.0.0.1:8100
```

## 推荐实验流程

1. 先运行 `scripts/import_data.py`
2. 再运行 `scripts/export_results.py`
3. 最后运行 `scripts/make_plots.py`
4. 如需同时刷新分析结果与图表，可直接运行 `task analysis:refresh`
5. 如需对接前端或搜索页，可启动 `task api:dev`
6. 需要补充分析时，直接在 `sql/` 里新增查询文件即可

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
