---
id: backend/ruoyi-error
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - backend/ruoyi-error
external_authority_required: false
---

# RuoYi Error Handling

> 启用条件：`{{config.stack.backend_framework}} == ruoyi`。

## ServiceException 5 类型规范

业务异常必须用 `ServiceException`，错误信息按 5 类分类（让用户一看就懂）：

| 类型 | 示例 | 触发时机 |
|------|------|---------|
| 业务违规 | `"xxx不能为空"` / `"xxx已存在"` | 字段校验、唯一性冲突 |
| 前置条件 | `"请先完成xxx操作"` | 状态机不允许的操作 |
| 权限不足 | `"无权执行xxx操作"` | 角色权限缺失（注：与 403 区分，403 是接口级，这是业务级）|
| 资源不存在 | `"xxx不存在或已删除"` | DB 查不到 / 软删除 |
| 系统错误 | `"系统繁忙，请稍后重试"` | 内部异常，**不要 `e.getMessage()` 透传** |

## GlobalExceptionHandler 模板

```java
@ExceptionHandler(ServiceException.class)
public AjaxResult handleServiceException(ServiceException e) {
    return AjaxResult.error(e.getMessage());
}

@ExceptionHandler(DuplicateKeyException.class)
public AjaxResult handleDuplicateKey(DuplicateKeyException e) {
    String detail = extractDuplicateDetail(e);  // 解析 SQLState 23505 → 字段中文名
    return AjaxResult.error("数据已存在：" + detail);
}

@ExceptionHandler(Exception.class)
public AjaxResult handleException(Exception e) {
    log.error("未捕获异常", e);
    return AjaxResult.error("系统繁忙，请稍后重试");  // 不透传 e.getMessage()
}
```

## DB 约束 → 错误提示映射

| SQLState | 含义 | 友好提示模板 |
|----------|------|------------|
| 23505 | UNIQUE 冲突 | `"<字段中文名>已存在"` |
| 23502 | NOT NULL 违反 | `"<字段中文名>不能为空"` |
| 23514 | CHECK 违反 | `"<字段中文名>取值不合法"` |
| 23503 | FK 违反 | `"<引用对象>不存在或被引用"` |
<!-- MySQL 对应码: 1062(唯一冲突) | 1048(NOT NULL) | 3819(CHECK) | 1452(外键) -->

## 反模式

| ❌ 禁止 | ✅ 正确 |
|--------|--------|
| `throw new RuntimeException(...)` | `throw new ServiceException(...)` |
| `e.getMessage()` 直接给前端 | 解析后用业务语言重写 |
| 数字错误码（"E001"）给前端用户看 | 中文业务描述 |
| `try { ... } catch (Exception e) { /* 静默 */ }` | 至少 `log.error()` + 抛业务异常 |
