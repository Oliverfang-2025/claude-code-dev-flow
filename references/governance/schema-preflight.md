# Schema 预检规则

> 通用规则 — 适用于所有使用 dev-flow 的项目。
> 项目级真源：`.claude/rules/schema-preflight.md`（缺失时降级读本文件）。

## 适用范围

约束所有涉及表结构 / 字段类型 / 约束 / 索引描述的 phase（design / plan / implement）。
铁律：禁止凭记忆写字段类型、约束、索引。

## Step 1: SNAPSHOT（写表结构前必做）

描述任何既有表的字段/类型/约束前，必须先抓取数据库实际 schema 作为 SNAPSHOT：

```bash
# 抓取目标表的完整 DDL
psql -c "\d+ {表名}"   # 或 pg_dump --schema-only -t {表名}
# 抓取索引
psql -c "\di+ {表名}_*"
```

SNAPSHOT 存入设计文档 §4.2 表结构定义的"DDL（必须可执行）"块上方，标注 `-- 来自 DB 实际 schema（YYYY-MM-DD 抓取）`。

## Step 2: 写表结构的强制项

| 必填项 | 禁止行为 |
|--------|---------|
| 字段类型（含精度/长度） | 凭记忆写 `varchar` 不写长度 |
| NOT NULL / DEFAULT / CHECK | 漏写约束 |
| 主键 / 唯一约束 / 外键 | 只写"主键自增"不写约束名 |
| 索引（含部分索引 WHERE） | 漏写 WHERE del_flag=0 |
| 字段注释（COMMENT ON COLUMN） | 漠视业务语义注释 |
| DDL 必须可执行 | 只给字段表格不给 DDL（违反 _common §database-operations） |

## Step 3: 变更类型标注

DDL 改动每条标注类型，便于 review 与回滚：

| 标注 | 含义 | 兼容性 |
|------|------|--------|
| `[NEW]` | 新增字段/表 | 向后兼容 |
| `[ALTER-TYPE]` | 改字段类型 | **需双写/灰度**，标注风险 |
| `[DROP]` | 删字段 | **破坏性**，必须确认无调用方 |
| `[INDEX]` | 新增索引 | 大表用 `CONCURRENTLY` |
| `[DATA]` | DML 数据修复 | 必须附回滚脚本 |

## 反模式（命中即返工）

| 反模式 | 正确做法 |
|--------|---------|
| "users 表有 id/name/email 三个字段" | SNAPSHOT 实际 schema，含类型/约束 |
| `ALTER TABLE ADD COLUMN x VARCHAR` 无长度 | 写 `VARCHAR(64)` 并说明依据 |
| 改字段类型直接 ALTER | 双写灰度，见 `[ALTER-TYPE]` |
| 只给字段表格不给 DDL | DDL 必须可执行（_common §database-operations 铁律） |

## 与 _common §database-operations 的关系

本规则是 §database-operations 铁律"必须输出可执行 SQL"的**预检层**——
写之前先 SNAPSHOT，写之后保证可执行。两者叠加，杜绝凭记忆写 schema。
