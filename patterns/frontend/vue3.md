---
id: frontend/vue3
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - frontend/vue3
external_authority_required: false
---

# Vue 3 Patterns

> 启用条件：`{{config.stack.frontend}} == vue3`。若项目使用 TypeScript，必须同时通过 `{{config.build.frontend_typecheck}}`。

## Composition API 状态建模

| 场景 | 推荐 | 禁止 / 风险 |
|------|------|-------------|
| 基础标量 | `const keyword = ref('')` | 用 `reactive({ keyword: '' })` 后到处解构导致丢响应式 |
| 表单对象 | `const form = reactive({...})` | 直接整体替换 `form = newForm` |
| 传给子组件 | `toRefs(state)` 或显式 props | 把 `reactive` 对象解构成普通变量 |
| 派生值 | `computed(() => ...)` | 在 watcher 中手动维护可推导状态 |
| 异步请求 | `loading/error/data` 三态 | 只用一个 `data`，失败时 UI 无状态 |

## Reactivity 陷阱

- 解构 `reactive` 对象前必须 `toRefs` / `storeToRefs`，否则模板和 watcher 不更新。
- `watch` 默认浅监听；监听对象字段优先写 getter：`watch(() => form.status, ...)`。
- `watchEffect` 只用于依赖简单且无竞态的副作用；请求类副作用必须有取消或序号保护。
- `ref([])` 数组更新优先整体赋值或使用会触发响应式的方法，不要改深层对象后忘记替换引用。
- `nextTick` 只用于等待 DOM 更新，不用于掩盖状态建模问题。

## 组件契约

- `defineProps` / `defineEmits` 必须声明类型；禁止父子组件靠隐式 `$attrs` 传关键业务字段。
- `v-model` 使用 `modelValue` / `update:modelValue` 或 `defineModel`，命名模型需写清楚字段名。
- props 只读；子组件修改需要 emit 事件，由父组件更新源状态。
- 列表组件必须使用稳定业务 key，禁止 `:key="index"`。
- 可复用组件暴露的 slots / emits 要在设计文档或组件注释中写清契约。

## TypeScript 约束

- API 返回值定义 DTO 类型，禁止把接口响应当 `any` 传入组件。
- 表单提交前做类型收窄：空字符串、`null`、`undefined` 与后端 DTO 语义一致。
- 事件处理器、路由参数、Pinia store state 必须有显式类型。
- 禁止用 `as any` 绕过组件 props、API DTO 或表单模型错误；必须解释并局部收敛。
- `vue-tsc --noEmit` 或项目等价命令必须作为硬门执行。

## 路由 / Store

- 路由 meta 中的权限、标题、缓存策略与菜单/后端权限保持一致。
- Pinia action 中的异步请求应返回明确结果或抛出业务异常，组件不解析裸错误字符串。
- store 只保存跨页面状态；页面局部查询条件和弹窗状态留在组件内。
- 离开页面时清理定时器、订阅、WebSocket、AbortController。

## 反模式速查

| 反模式 | 后果 | 修正 |
|--------|------|------|
| `const { foo } = reactiveState` | `foo` 不再响应式 | `const { foo } = toRefs(reactiveState)` |
| watcher 里无条件请求 | 快速输入导致旧响应覆盖新响应 | debounce + AbortController / requestId |
| `onMounted` 注册监听不清理 | 页面切换后重复触发 | `onBeforeUnmount` 清理 |
| 全局 store 放弹窗开关 | 跨页面串状态 | 放回页面组件 |
| `as any` 修类型错误 | 类型门禁失效 | 定义 DTO / narrowing / adapter |
