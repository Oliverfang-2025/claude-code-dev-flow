# Coding Standards — 编码规范

> 来源：复刻自 JS-CIM `coding-standards`。语言无关核心 + 按 stack 分支。

## 核心原则（所有 stack）

### KISS — 保持简单
- 选最直观、最低复杂度的实现
- 拒绝不必要的设计 / 抽象
- 单一调用方代码不抽象成独立函数 / 类

### YAGNI — 不预留未来
- 只实现当前明确需要的功能
- 不为"未来可能"预留接口 / 配置 / 策略模式
- 删除未使用代码 / 依赖

### DRY — 不重复
- 主动识别重复逻辑
- 提取公共抽象，但**仅在重复 ≥ 3 次**时

### SOLID
| 字母 | 原则 | 实践 |
|------|------|------|
| S | 单一职责 | 一个类 / 函数只做一件事 |
| O | 开闭原则 | 扩展应对变化，不改老代码 |
| L | 里氏替换 | 子类可替换父类 |
| I | 接口隔离 | 接口小而专一 |
| D | 依赖倒置 | 依赖抽象不依赖实现 |

## 命名规范

| 类型 | 规范 | 示例 |
|------|------|------|
| 类 / 接口 | PascalCase | `UserService` |
| 方法 / 函数 / 变量 | camelCase（多数语言） / snake_case（python/rust） | `getUserById` / `get_user_by_id` |
| 常量 | UPPER_SNAKE | `MAX_RETRY_COUNT` |
| 私有字段 | 语言惯例 | Java: `private`；Python: `_underscore` |
| DB 表 | snake_case | `order_item` |
| DB 列 | snake_case | `created_at` |
| Branch | kebab-case | `feature/user-login` |

## 后端通用

- 异常处理：业务异常专用类型（不是泛型 `Exception` / `RuntimeException`）
- 事务：`@Transactional(rollbackFor = Exception.class)`，避免吞默认 `RuntimeException` 才回滚
- 日志：error 级别附 stack；info 级别记关键业务节点；不打 password / token

## 前端通用

- 组件按文件分（不要一个文件 1000 行）
- props 单向数据流（子改父用 emit）
- 全局状态用 store；不滥用全局变量

## 数据库通用

- 主键统一 `id`（如项目惯例不同则统一即可）
- 软删除字段统一 `del_flag` / `deleted` / `is_deleted`
- 时间戳字段统一 `created_at` / `updated_at`
- 索引命名 `idx_<table>_<columns>`

## Stack 专属

| stack | 详细规范 |
|-------|---------|
| Java + JDK 8 | `patterns/language/jdk8-compat.md` |
| MyBatis | `patterns/orm/mybatis.md` |
| Vue 2 + Element UI | `patterns/frontend/vue2-element.md` |
| Vue 3 | `patterns/frontend/vue3.md` |
| React | `patterns/frontend/react.md` |
| RuoYi | `patterns/backend/ruoyi-error.md` |

## 反模式速查

| 反模式 | 正确做法 |
|--------|---------|
| 一个 PR 既改业务又顺手重构 | 拆分 PR；重构单独提 |
| `try { ... } catch (Exception e) {}` 吞异常 | 至少 `log.error()` |
| 复制粘贴 5 个相似函数 | 提取公共函数 |
| 魔法数字 `if (x == 7)` | 用枚举或常量 |
| 注释代码留 history | 直接删，靠 git 找 |
