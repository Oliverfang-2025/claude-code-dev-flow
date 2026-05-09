# JDK 8 Compatibility

> 启用条件：`{{config.stack.language}} == java && {{config.stack.jvm_version}} == 8`。

## 禁用 API（编译时直接报错）

| 禁用 | 替代（JDK 8 兼容） |
|------|------------------|
| `var` 关键字 | 显式类型 |
| `List.of()` / `Map.of()` / `Set.of()` | `Arrays.asList()` / `Collections.unmodifiableMap(new HashMap...)` |
| `stream.toList()` | `stream.collect(Collectors.toCollection(ArrayList::new))` |
| `Collectors.toUnmodifiableList()` | `Collections.unmodifiableList(stream.collect(toList()))` |
| `String.isBlank()` / `String.strip()` | `StringUtils.isBlank()` / `StringUtils.trim()` |
| `Files.writeString()` | `Files.write(path, content.getBytes())` |
| `Optional.isEmpty()` | `!opt.isPresent()` |
| `Map.entry(k, v)` | `new AbstractMap.SimpleEntry<>(k, v)` |
| `Stream.iterate(seed, hasNext, next)` | `Stream.iterate(seed, next).limit(n)` |

## 项目特定建议

- 日期统一用 `java.util.Date` + `DateUtils`（不用 `LocalDateTime`，与项目 RuoYi 框架兼容）
- Service 返回值不用 `Optional`（不符合 RuoYi 惯例，前端解析麻烦）
- 数值字段用 `BigDecimal`（金额 / 精度敏感）；不用 `double`

## Checkstyle 规则常见命中

- `Collectors.toList()` 被禁 → 改用 `toCollection(ArrayList::new)`
- import 顺序错乱
- `@author` 标签缺失（如项目要求）

## 自动修复脚本（可选）

dev-flow `verifiers/build.md` 编译失败时，识别 `error: unsupported in -source 1.8` 后自动按上方表替换。
