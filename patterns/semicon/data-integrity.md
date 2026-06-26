# 数据完整性 Pattern（ALCOA+ + 审计字段 + 电子签名 + 留档）

> 启用条件：`config.patterns_enabled` 含 `semicon/data-integrity`。
> 适用场景：封测合规要求（FDA 21 CFR Part 11 / GxP / IATF16949），数据不可篡改、可归属、可追溯。
> 这是 G7 数据完整性硬门（TASK-2.1）的规则真源。

## ALCOA+ 原则

| 字母 | 含义 | 落地 |
|------|------|------|
| A | Attributable（可归属） | 每条记录含 created_by/updated_by（操作员 ID） |
| L | Legible（可读） | 不用模糊编码，字段语义清晰 |
| C | Contemporaneous（同时性） | 记录时间 = 操作时间，禁止事后补录 |
| O | Original（原始） | 保留原始 STDF/数据快照，不只存加工结果 |
| A | Accurate（准确） | 校验/约束防错数据 |
| + Complete | 完整 | 不删记录，用状态/软删表达 |
| + Consistent | 一致 | 时间戳统一时区/格式 |
| + Enduring | 持久 | 留档期内不可物理删除 |
| + Available | 可得 | 审计期随时可查 |

## 编号步骤

1. **审计字段强制**：所有业务表含 `created_by/created_at/updated_by/updated_at`，框架层（MyBatis Interceptor / JPA @EntityListeners）自动注入，禁止业务代码手填
2. **不可篡改审计日志**：审计表 `audit_log` 含 `record_hash`（前一条 hash + 本条内容 hash 链式），改任何历史记录会断链 → 检测到
   ```sql
   audit_id | entity | op | before | after | user | ts | prev_hash | record_hash
   -- record_hash = sha256(prev_hash || entity||op||after||user||ts)
   ```
3. **电子签名**（21 CFR Part 11）：关键操作（Recipe 批准/Lot Scrap/Release）需双签（操作人 + 复核人），签名含意图+时间戳+用户 ID，不可复用密码
4. **软删非物理删**：`del_flag`/`deleted` 表达删除，原始记录保留满足留档期；唯一索引用 partial（WHERE del_flag=0）
5. **留档周期**：按合规要求配置（如 FDA 7 年/IATF 15 年），到期的记录归档而非删除，归档只读
6. **关键参数变更全审计**：Recipe/工艺参数/SPC 控制限变更，前后值都记审计（不只是"改了"）

## 伪代码（链式哈希审计）

```java
public void audit(String entity, String op, Object before, Object after) {
    AuditLog prev = auditRepo.findLast(entity);
    String prevHash = prev != null ? prev.getRecordHash() : GENESIS;
    String content = entity + op + toJson(after) + currentUser() + now();
    String recordHash = sha256(prevHash + content);
    auditRepo.save(new AuditLog(entity, op, before, after, currentUser(), now(), prevHash, recordHash));
}

// 完整性校验（定时跑）
public boolean verifyChain(String entity) {
    String prev = GENESIS;
    for (AuditLog log : auditRepo.findAllByEntityOrderByTs(entity)) {
        if (!log.getRecordHash().equals(sha256(prev + log.content()))) return false;  // 断链=被篡改
        prev = log.getRecordHash();
    }
    return true;
}
```

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| 审计可改 | audit_log 可 UPDATE/DELETE | 触发器禁止改 + 链式 hash 检测 |
| 操作员字段空 | 业务代码漏填 | 框架层自动注入 |
| 物理删记录 | DELETE FROM | 软删 + 留档期 |
| 单签冒充双签 | 同人两次签 | 双签需不同用户 ID |
| 事后补录时间 | 手填 created_at | 用 DB now()，禁止业务层传时间 |

## 关联

- G7 硬门定义见 `references/auto-mode.md`（TASK-2.1）
- review-audit 第 11 维度（数据完整性）见 `prompts/review-audit.md`
- 工序事件表 audit_hash 字段见 design-template §4.5
