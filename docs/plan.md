# 架构方案 (plan)

> 本文档定义 HOW——技术选型、模块划分、数据库设计、接口契约。
> 需求定义见 [spec.md](spec.md)，任务清单见 [tasks.md](tasks.md)。

---

## 1. Architecture Decision（架构决策）

### AD-1: 三层架构

```
┌──────────────────────────────┐
│  Web 层 (streamlit)          │  ← 用户交互
│  不发起 HTTP 请求             │
├──────────────────────────────┤
│  Models 层 (SQLAlchemy)      │  ← ORM 映射
│  不处理业务逻辑               │
├──────────────────────────────┤
│  Collectors 层 (requests)    │  ← 数据采集
│  不导入 streamlit             │
└──────────────────────────────┘
         ↑ PostgreSQL
```

**决策理由：** 各层只依赖下层不依赖上层。采集器可独立运行（CLI），Web 层只读数据库。替换任何一层不影响其他。

### AD-2: 技术选型

| 层级 | 技术 | 版本 | 决策理由 |
|------|------|------|---------|
| 语言 | Python | 3.12.3 (WSL) | 当前 WSL 已安装版本 |
| 数据库 | PostgreSQL | 16 (apt) | 窗口函数支持时间序列分析；JSONB 存半结构化数据；比 SQLite 更强的聚合查询 |
| ORM | SQLAlchemy | 2.0 | Python ORM 标准，Alembic 管理迁移 |
| 可视化 | Streamlit | 1.58 | 零前端代码的数据看板框架，原生支持 DataFrame |
| 爬虫 | requests + BS4 | latest | 轻量 HTTP 客户端，无浏览器依赖 |
| PDF | pdfplumber | latest | 就业质量报告 PDF 表格提取 |

### AD-3: 环境

| 组件 | 位置 |
|------|------|
| Python | WSL (Ubuntu 24.04) |
| PostgreSQL | WSL (apt 安装)  |
| 项目代码 | Windows 文件系统，通过 `/mnt/e/` 挂载到 WSL |
| 数据存储 | PostgreSQL `/var/lib/postgresql`（WSL 内） |

---

## 2. Module Breakdown（模块划分）

```
src/
├── models/              # 数据模型（10 张表）
│   ├── base.py          # Base = DeclarativeBase
│   ├── university.py    # University（大学基础信息）
│   ├── major.py         # Major（本科专业目录）
│   ├── university_major.py  # UniversityMajor（大学-专业关联）
│   ├── discipline_category.py  # DisciplineCategory（14个学科门类）
│   ├── discipline_assessment.py # DisciplineAssessment（学科评估等级）
│   ├── employment.py    # Employment（就业率/薪资 — 核心表）
│   ├── ranking.py       # Ranking（软科排名）
│   ├── salary.py        # Salary（行业薪资参考）
│   ├── industry.py      # Industry（行业趋势）
│   └── data_source.py   # DataSource（采集日志）
│
├── collectors/          # 数据采集器
│   ├── base.py          # BaseCollector（抽象基类：fetch/parse/save + 重试/日志）
│   ├── university_collector.py  # 教育部 API + 种子兜底
│   ├── major_collector.py       # 种子数据（503 个专业）
│   └── ranking_collector.py    # 软科 HTML → 种子兜底（Top 50）
│
├── db/                  # 数据库连接管理
│   ├── connection.py    # engine + SessionLocal + get_session()
│   └── __init__.py
│
├── web/                 # Streamlit 看板
│   └── app.py           # 4 个 Tab：总览/大学/专业/排名
│
config/
└── settings.py          # DATABASE_URL、路径配置（读取 .env）

scripts/
├── init_db.py           # 建表 + 学科门类种子数据
├── run_collector.py     # 统一采集入口（--source 参数）
├── verify_db.py         # 数据库状态验证
└── setup_pg.sh          # WSL PostgreSQL 初始化
```

---

## 3. Interface Contracts（接口契约）

### 3.1 采集器接口

所有采集器必须遵守以下契约：

```python
class BaseCollector(ABC):
    name: str          # 采集器标识（用于日志）
    source_url: str    # 数据来源 URL
    table_name: str    # 目标表名

    @abstractmethod
    def fetch(self) -> Any:
        """从数据源获取原始数据，返回原始对象"""

    @abstractmethod
    def parse(self, raw_data: Any) -> list[dict]:
        """解析为 list[dict]，每个 dict 对应一条记录"""

    @abstractmethod
    def save(self, records: list[dict]) -> int:
        """写入数据库，返回入库条数"""

    def run(self) -> dict:
        """完整流程，返回 {collector, status, records, error, elapsed}"""
```

所有采集器独立文件，命名：`{data_type}_collector.py`。

### 3.2 数据库连接接口

```python
# src/db/connection.py
engine: Engine          # SQLAlchemy 引擎（3-5 连接池）
SessionLocal: sessionmaker[Session]   # Session 工厂

def get_session() -> Session:
    """返回一个新的数据库 Session，调用方负责 close()"""
```

### 3.3 采集入口接口

```python
# scripts/run_collector.py
# 用法：
#   python scripts/run_collector.py                # 全部
#   python scripts/run_collector.py --source university  # 指定
```

---

## 4. Database Design

### 4.1 实体关系

```
universities ──1:N── university_majors ──N:1── majors ──N:1── discipline_categories
      │                                                │
      ├──1:N── rankings                                ├──1:N── discipline_assessments
      ├──1:N── employments (university_id + major_code + year)
      │
salaries (independent reference table)
industries (independent reference table)
data_sources (audit log, no FK)
```

### 4.2 核心表索引策略

| 表 | 索引 | 用途 |
|----|------|------|
| `employments` | `(major_code, year, employment_rate DESC)` | 按专业查就业率排行 |
| `employments` | `(university_id, major_code, year)` | 查某大学某专业历年数据 |
| `rankings` | `(source, year, total_rank)` | 排名查询 |
| `universities` | `(level)`, `(province)` | 筛选 |

### 4.3 关键查询模式

**US-1：按专业查高校就业对比**
```sql
SELECT u.name, u.level, e.employment_rate, e.avg_salary
FROM employments e
JOIN universities u ON e.university_id = u.id
WHERE e.major_code = :code AND e.year = :year AND u.level = ANY(:levels)
ORDER BY e.employment_rate DESC NULLS LAST
LIMIT 20;
```

**US-3：专业就业趋势**
```sql
SELECT e.year,
       ROUND(AVG(e.employment_rate), 2) AS avg_rate,
       ROUND(AVG(e.avg_salary), 0) AS avg_salary,
       COUNT(DISTINCT e.university_id) AS uni_count
FROM employments e
WHERE e.major_code = :code AND e.year BETWEEN :start AND :end
GROUP BY e.year ORDER BY e.year;
```

**综合评分**（物化视图优化）
```sql
-- 加权评分: 就业率×0.40 + 薪资归一化×0.30 + 排名归一化×0.20 + 学科评估×0.10
CREATE MATERIALIZED VIEW mv_comprehensive_score AS ...
```

---

## 5. Risk Assessment（风险评估）

| 风险 | 概率 | 影响 | 缓解措施 |
|------|------|------|---------|
| **就业数据源不可用** | 高 | 核心功能缺失 | 种子数据兜底 + 支持手动录入 |
| **目标网站反爬** | 中 | 采集失败 | 低频率请求 + 种子数据 + 手动下载备选 |
| **PostgreSQL 数据丢失** | 低 | 灾难性 | 每月 pg_dump + 所有采集脚本可重放 |
| **Python 版本升级不兼容** | 低 | 程序崩溃 | 锁定 Python 3.12，pyproject.toml 约束版本 |
| **WSL 环境损坏** | 低 | 环境重建 | setup_pg.sh + init_db.py 可一键重建 |
| **就业报告 PDF 格式不统一** | 高 | 解析失败率高 | 优先覆盖 985/211，关键词正则提取，失败则手动 |
| **数据量随时间增长** | 低 | 查询变慢 | 物化视图 + 合理索引 + 5 年归档策略 |

---

> **Plan 版本：** v1.0
> **对应 Spec 版本：** spec.md v1.0
> **对应 Constitution 版本：** constitution.md v1.0
