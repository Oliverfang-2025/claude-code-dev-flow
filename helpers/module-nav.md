# Module Navigator

> 来源：复刻自 OSAT-X `module-nav`。
> dev-flow 不再硬编码模块导航；项目可在 `.dev-flow/modules.md` 提供自定义导航表。

## 工作模式

dev-flow 启动时检查项目根 `.dev-flow/modules.md`：

| 文件存在 | 行为 |
|---------|------|
| ✅ | Read 该文件作为模块导航来源 |
| ❌ | 按 `{{config.paths.backend_src}}` / `{{config.paths.frontend_src}}` 自动推断（看子目录） |

## `.dev-flow/modules.md` 模板

```markdown
# 项目模块导航

## 业务模块清单

| 模块代号 | 业务名 | 后端 Controller 路径 | 前端 Vue 路径 | 菜单 ID 范围 |
|---------|------|-------------------|-------------|------------|
| md     | 主数据 | `.../md/controller/` | `views/md/` | 1000-1999 |
| pro    | 生产 | `.../pro/controller/` | `views/pro/` | 2000-2999 |
| wm     | 仓储 | `.../wm/controller/` | `views/wm/` | 3000-3999 |
| qc     | 品质 | `.../qc/controller/` | `views/qc/` | 4000-4999 |
| ...    | ...  | ...               | ...         | ...        |

## 跨模块依赖图

```
md ─→ pro ─→ wm
  ↘   ↓   ↗
    qc
```

## 关键参考实现

| 场景 | 参考模块 | 参考文件 |
|------|---------|---------|
| 复杂状态机 | wf | `WorkflowEngine.java` |
| 软删除 + Partial Index | md | `md_item.sql` |
| 跨模块异步事件 | pro | `pro/event/*.java` |
```

## 触发场景

- 用户："这个功能在哪个模块" → Read modules.md 答 / 缺失则自动推断
- 用户："找 XX 的 Controller" → 按 modules.md 定位 / 否则全局 Glob
- 用户："菜单 ID 是多少" → 看 modules.md 的 ID 范围

## 自动推断（modules.md 缺失时）

```bash
# 后端模块（如适用）
ls -d {{config.paths.backend_src}}*/  # 列出顶级业务模块

# 前端模块
ls -d {{config.paths.frontend_src}}*/
```

## 维护建议

每新增业务模块时，更新 `.dev-flow/modules.md`：
- 加入模块清单行
- 更新依赖图
- 记录关键参考实现
