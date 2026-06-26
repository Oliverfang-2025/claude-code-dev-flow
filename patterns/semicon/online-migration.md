# 在线迁移 Pattern（CREATE INDEX CONCURRENTLY + 分批 backfill + 双写灰度）

> 启用条件：`config.patterns_enabled` 含 `semicon/online-migration`。
> 适用场景：封测大表（die/param_measurement 千万-亿级）在线 schema 变更与数据迁移，不停机。

## 适用场景

- 大表加索引/加列/改类型
- 数据回填（新增非空列填默认值）
- 表结构重构（拆表/合并）双写灰度切换

## 编号步骤

1. **索引并发建**（PostgreSQL）：`CREATE INDEX CONCURRENTLY` 不锁表，但耗时长；禁止在生产用普通 `CREATE INDEX`（锁写）
2. **加列分两步**：
   ```sql
   -- Step1: 加列（可空，瞬时，不锁表）
   ALTER TABLE die ADD COLUMN new_col VARCHAR(32);
   -- Step2: 分批 backfill 默认值（小事务，不锁）
   -- Step3:（如需非空）backfill 完后加 NOT NULL 约束
   ```
3. **分批 backfill**：按主键分片，每批 N 千行小事务，避免长事务锁 + WAL 暴涨
   ```sql
   -- 循环直到影响 0 行
   UPDATE die SET new_col = compute_default(id)
   WHERE id BETWEEN :start AND :start+:batch
     AND new_col IS NULL;
   ```
4. **改类型用双写**（破坏性变更）：
   - 加新列（新类型）→ 双写新旧列 → backfill 新列 → 读切到新列 → 验证 → 删旧列
   - 禁止直接 `ALTER COLUMN TYPE`（锁全表 + 重写）
5. **灰度切换表结构**（拆表场景）：
   - 双写期：同时写旧表 + 新表
   - 校验期：对账（旧表聚合 == 新表聚合）
   - 切读：读改到新表（灰度 10%→100%）
   - 清理：停旧表写 + 删旧表
6. **回滚预案**：每步都可回滚（双写期间删新列即可；切读后改回旧表读）

## 伪代码（分批 backfill）

```python
def backfill(conn, batch=5000):
    cur = conn.cursor()
    while True:
        n = cur.execute("""
            UPDATE die SET new_col = left(bin::text, 2)
            WHERE die_id IN (
                SELECT die_id FROM die WHERE new_col IS NULL LIMIT %s FOR UPDATE SKIP LOCKED
            )
        """, (batch,))
        conn.commit()
        if cur.rowcount == 0: break
        time.sleep(0.1)  # 抑制负载
```

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| 锁表 | 生产 CREATE INDEX（非 CONCURRENTLY）| CONCURRENTLY |
| 长事务 | 单大事务 backfill | 分批小事务 |
| WAL 暴涨 | 批太大 | 小批 + sleep 抑制 |
| 类型改失败 | 直接 ALTER TYPE | 双写新列 |
| 双写不一致 | 切读前未对账 | 强制对账校验 |

## 关联

- schema 变更走 design-template §13 数据库变更脚本
- 破坏性变更标注 `[ALTER-TYPE]`/`[DROP]`（见 `references/governance/schema-preflight.md`）
