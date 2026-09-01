---
id: frontend/vue2-element
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - frontend/vue2-element
external_authority_required: false
---

# Vue 2 + Element UI Patterns

> 启用条件：`{{config.stack.frontend}} == vue2-element`。来源：复刻自 OSAT-X `vue2-element-crud-page`。

## Vue 2 反应式陷阱

| 陷阱 | 错误写法 | 正确写法 |
|------|---------|---------|
| 新增属性 | `this.obj.foo = 1` | `this.$set(this.obj, 'foo', 1)` |
| 数组替换 | `this.arr[0] = x` | `this.$set(this.arr, 0, x)` 或 `this.arr.splice(0, 1, x)` |
| 命名冲突 | `data: () => ({ _foo: 1 })` | 不用 `_` / `$` 开头（Vue 2 内部保留） |
| v-for key | `:key="index"` | `:key="item.businessId"`（业务 ID，不是 index） |
| props 修改 | 子组件 `this.value = ...` | `this.$emit('update:value', ...)` |

## API 调用规范

- ❌ 直接传 Date 对象给 API（后端 JSON 反序列化会崩）
- ✅ 转 `YYYY-MM-DD` 或 ISO 格式字符串后再传
- ❌ 分散调用 API（列表/详情各自实现）
- ✅ 用 `this.getList()` 封装，统一刷新逻辑
- ❌ `alert()` / `console.error` 给用户看错误
- ✅ `this.$modal.msgError()` / `this.$modal.confirm()`

## Element UI 表单规范

- 表单验证用 `rules` 对象（声明式），不在 `submit()` 手动验证
- Dialog 关闭必须 `this.reset()` 清表单 + 清 `validated` 状态
- Table 列宽用 `width` / `min-width`，避免 overflow（用 `show-overflow-tooltip`）
- 表单提交按钮 `:loading="submitting"` 防重复点击

## 步骤式向导（Wizard）

`validateField(step1Fields)` **仅验证当前 step 字段**，禁止 `validate()` 全表校验：
- 错：会把 Step 2 的红错串到 Step 1
- 对：每步独立 `validateField(stepNFields)`，切换前 `clearValidate(['nextStepFields'])`

## API 返回类型对齐（如 `{{config.stack.backend_framework}}` 用 RuoYi）

| 后端 | 前端取值 |
|------|---------|
| `AjaxResult.success(data)` | `res.data` |
| `TableDataInfo` (分页) | `res.rows` + `res.total` |
| `toAjax(int)` (受影响行数) | ❌ 不可用，前端拿不到对象 |

新建 / 编辑接口禁止返回 `toAjax(rows)`，必须返回完整对象（含主键 ID）。

## 权限指令

- 后端 `{{config.permissions.backend_annotation}}("xxx:yyy:add")`
- 前端按钮 `{{config.permissions.frontend_directive}}="['xxx:yyy:add']"`
- 字典字符串完全一致（不能有空格 / 大小写差异）

## 路由规范

- 路由路径与 `{{config.permissions.menu_table}}` 中的 path 一致
- `meta.activeMenu` 指向父级菜单（高亮）
- 动态路由（如 `/edit/:id`）需要在 `Layout` 下注册

## 反模式速查

| 禁止 | 原因 |
|------|------|
| `evaluate(.click())` 测卡片选中 | 不触发 `@click.native` / mousedown，用真实点击 |
| 直接修改 `this.$store.state.xxx` | 必须通过 mutation；用 commit |
| `setInterval` 不在 `beforeDestroy` 清理 | 内存泄漏 |
