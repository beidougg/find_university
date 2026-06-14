# 架构方案 Phase 2 (plan)

> Phase 1 plan 见 [../001-mvp/plan.md](../001-mvp/plan.md)。
> Phase 2 不改变 Phase 1 的三层架构，仅新增一个采集器和一个看板标签页。

---

## 1. Phase 2 增量模块

```
src/
├── collectors/
│   └── employment_collector.py  ← 🆕 PDF 下载 + 关键词提取 + 入库
│
├── web/
│   └── app.py                   ← 改造：新增"就业分析"标签页
│
scripts/
└── probe_employment_pdf.py      ← 🆕 探测脚本：下载1份PDF验证解析
```

---

## 2. employment_collector 设计

### 2.1 数据流

```
985高校就业网 URL
      ↓
下载 PDF → data/raw/{大学名}/{年份}.pdf
      ↓
pdfplumber 提取文本
      ↓
正则匹配关键词 → 提取数值
      ↓
对照 spec §5 口径定义 → 标注 data_quality
      ↓
upsert → employments 表
```

### 2.2 采集策略

| 策略 | 说明 | 优先级 |
|------|------|--------|
| **按大学配置** | 每所大学一个 `dict`：就业网 URL + PDF 命名规则 + 特殊解析规则 | 默认 |
| **关键词正则** | spec §5.3 中定义的 6 组关键词正则，80% 的 PDF 可直接匹配 | 通用 |
| **种子数据兜底** | 对于 PDF 解析失败的大学，手动收集就业数据写入 seed | 兜底 |

### 2.3 PDF 搜索 URL 模式

985 大学的就业报告通常发布在：
- `{大学官网}/jyw/jyzl.htm` — 就业质量报告列表页
- `{大学官网}/xxgk/jyzl.htm` — 信息公开 → 就业质量
- 搜索引擎关键词：`site:{大学域名} 毕业生就业质量年度报告 {年份}`

### 2.4 接口约定

```python
class EmploymentCollector(BaseCollector):
    name = "employment_collector"
    table_name = "employments"

    def fetch(self) -> list[dict]:
        # 遍历高校列表 → 下载PDF → 提取文本 → 返回 raw records

    def parse(self, raw_data) -> list[dict]:
        # 正则提取数值，对照口径标注

    def save(self, records) -> int:
        # upsert to employments
```

---

## 3. 看板改造

Phase 2 在现有 4 个标签页基础上新增 1 个：

```
现有: 总览 | 大学查询 | 专业查询 | 排名
新增: 就业分析  ← 🆕
```

"就业分析"标签页包含：
- **US-1:** 按专业名搜索 → 就业率排行榜
- **US-2:** 省份多选 + 学科门类 → 就业列表
- **US-0a:** 考研率 Top / 就业率 Top 双榜
- **US-3:** 折线图趋势

---

## 4. 就业采集配置数据

每所 985 大学需要预先整理以下信息：

```python
UNI_PDF_SOURCES = [
    {
        "name": "清华大学",
        "employ_site": "https://career.tsinghua.edu.cn/jyzl.htm",
        "pdf_url_pattern": None,  # 在列表页动态发现
    },
    ...
]
```

优先手动整理 10 所顶尖 985 的就业网 URL，其余用搜索引擎发现。

---

> **Plan 版本：** v2.0
> **对应 Spec 版本：** spec.md v2.0
