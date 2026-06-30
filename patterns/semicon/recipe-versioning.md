---
id: semicon/recipe-versioning
domain: semicon
classification: domain-data
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/recipe-versioning
external_authority_required: true
---

# Recipe 版本管理 Pattern（含 ECN 变更评估）

> 启用条件：`config.patterns_enabled` 含 `semicon/recipe-versioning` 且 `config.complexity_factors.involves_process_params == true`。
> 适用场景：封测工艺配方（Recipe）版本控制 + 生效区间 + 工程变更通知（ECN）影响评估。

## 适用场景

- 测试程序/工艺参数 Recipe 版本迭代
- 新 Recipe 灰度上线（部分 Lot 试用 → 全量）
- ECN 变更时评估在制 Lot 影响（是否返工/降级/放行）

## Recipe 版本模型

| 字段 | 说明 |
|------|------|
| recipe_id | Recipe 主键（逻辑配方） |
| version | 版本号（语义化 major.minor） |
| status | Draft / Approved / Active / Superseded / Retired |
| effective_from | 生效起始时间/批次 |
| effective_to | 生效结束（被 Superseded 时填） |
| approved_by | 批准人（电子签名，见 data-integrity.md） |
| change_reason | 变更原因（关联 ECN 编号） |

> 同一 recipe_id 同一时刻**只有一个 Active 版本**；Approved 可多个（待生效）；Superseded 保留可追溯。

## 编号步骤

1. **版本不可变**：Recipe 版本一旦 Active，内容只读；改参数 = 新建版本（major 破坏性/minor 兼容），禁止原地改
2. **生效区间校验**：Lot 加工时按 `(recipe_id, 加工时间)` 查当刻 Active 版本，跨版本切换点 Lot 用进站时刻定版
3. **灰度切换**（Supersede 流程）：
   - 新版本先 Approved（不生效）
   - 灰度：指定 N 个 Lot 引用新版本（写 lot.recipe_version_override）
   - 验证 OK → 新版本 Active + 旧版本 Superseded（effective_to = 切换时刻）
   - 验证失败 → 新版本 Retired，旧版本保持 Active
4. **ECN 影响评估**：ECN 触发 Recipe 变更时，强制产出影响清单：
   ```
   SELECT lot_id, current_op, status FROM lot
   WHERE recipe_version = :old_ver AND status IN ('Running','Hold')
   -- 逐 Lot 评估：返工 / 降级 Bin / 放行（人工决策，记审计）
   ```
5. **回流追踪**：因 ECN 返工的 Lot，rework_from_op + change_reason(=ECN编号) 必填，可追溯"这批为什么返工"
6. **审计**：版本切换全审计（谁批/何时/新旧版本号/ECN 号）

## 伪代码（灰度切换）

```java
@Transactional
public void activateRecipe(Long recipeId, Long newVerId, String ecnNo) {
    RecipeVersion active = recipeRepo.findActive(recipeId)
        .orElseThrow(() -> new NoActiveVersionException(recipeId));
    RecipeVersion next = recipeRepo.findById(newVerId).get();
    if (next.getStatus() != Status.Approved) throw new NotApprovedException();

    // 影响评估清单（ECN 必填）
    List<Lot> affected = lotRepo.findByRecipeVersion(active.getId(), IN_PRODUCTION);
    if (affected.size() > 0 && ecnNo == null) throw new EcnRequiredException();

    active.setEffectiveTo(now()); active.setStatus(Status.Superseded);
    next.setEffectiveFrom(now()); next.setStatus(Status.Active);
    recipeRepo.saveAll(List.of(active, next));
    auditLog.record(recipeId, "RECIPE_SWITCH",
        active.getVersion()+"→"+next.getVersion()+" ECN="+ecnNo, currentUser());
}
```

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| 原地改 Active Recipe | 直接 UPDATE 参数 | 版本不可变，新建版本 |
| 双 Active | 切换时忘 Supersede 旧版本 | 同事务内 Supersede + Activate |
| 跨版本 Lot 用错版 | 按 Lot 创建时刻定版 | 按进站时刻定版 |
| ECN 无影响评估 | 直接切版本 | 强制查在制 Lot + 记决策 |
| 返工丢 ECN 关联 | rework 不填 change_reason | 强制 change_reason=ECN号 |

## 关联

- 工序事件表记录 recipe_id（design-template §4.5 process_event）
- 设备联机下发 Recipe 见 `patterns/semicon/secs-gem.md`
- ECN 审批电子签名见 `patterns/semicon/data-integrity.md`
