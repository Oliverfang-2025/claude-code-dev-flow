---
id: frontend/react
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - frontend/react
external_authority_required: false
---

# React Patterns

> 启用条件：`{{config.stack.frontend}} == react`。TypeScript React 项目必须通过 `{{config.build.frontend_typecheck}}` 或等价 `tsc --noEmit`。

## Hooks 基线

| 场景 | 推荐 | 禁止 / 风险 |
|------|------|-------------|
| 副作用 | `useEffect` 返回 cleanup | 订阅、timer、请求不清理 |
| 派生状态 | render 中计算或 `useMemo` | `useEffect + setState` 复制可推导数据 |
| 回调 | `useCallback` 只包传给子组件的稳定回调 | 为了“性能”包所有函数 |
| 远程数据 | loading/error/data 三态 | 只存 data，失败和空态不可区分 |
| 表单 | controlled component 或成熟表单库 | 同一字段混用 controlled/uncontrolled |

## useEffect 规则

- dependency array 必须完整；禁用 eslint exhaustive-deps 需要写明原因。
- 请求副作用必须处理竞态：`AbortController`、requestId 或数据层库取消机制。
- `setInterval`、事件监听、WebSocket、ResizeObserver 必须在 cleanup 中释放。
- 不在 effect 中同步派生 props/state；能在 render 中计算就不额外落 state。
- 不把对象/数组字面量直接放依赖；用 `useMemo` 或把依赖拆成稳定标量。

## 受控组件与表单

- 输入框、选择框、日期等表单字段要有单一数据源。
- `value` 不允许在 `undefined` 和字符串/数组之间切换；初始化为空字符串、空数组或 `null` 需统一。
- 提交前把 UI 值转换为 API DTO：日期、枚举、金额、空值语义显式处理。
- 表单按钮必须有 submitting 状态，防重复提交。
- 服务端校验错误要能映射回字段或表单级错误，不只 `console.error`。

## TypeScript 约束

- 组件 props、API DTO、路由参数和表单模型必须有显式类型。
- 禁止把 API 响应作为 `any` 直接透传到 UI；用 adapter 收敛后再渲染。
- discriminated union 用于多状态 UI：`idle | loading | success | error`。
- `React.FC` 是否使用按项目约定统一；children 类型必须明确。
- `tsc --noEmit` 或项目等价命令必须作为硬门执行。

## 渲染与性能

- 列表 key 使用稳定业务 ID，禁止 index key 绑定可增删排序列表。
- 大列表使用分页、虚拟滚动或窗口化；不要一次渲染上万行 DOM。
- expensive derived data 用 `useMemo`，但先确认计算确实昂贵。
- Context 拆分读写和领域，避免一个大 Context 导致整页重渲染。
- `memo` / `useCallback` 只在可观测重渲染问题上使用，避免增加复杂度。

## 反模式速查

| 反模式 | 后果 | 修正 |
|--------|------|------|
| effect 依赖缺项 | 读到旧闭包数据 | 补依赖或重构为 reducer/action |
| 请求无取消 | 旧请求覆盖新页面状态 | AbortController / requestId |
| 派生状态落两份 | 状态不一致 | render 计算 / useMemo |
| index key | 编辑、删除、排序时 UI 串行 | 使用业务 ID |
| `as any` 修红 | 类型门禁失效 | 定义 DTO、adapter 或类型守卫 |
