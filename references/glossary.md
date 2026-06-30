# dev-flow Glossary

## phase

dev-flow 的一个固定工作阶段，例如 design、plan、implement、commit。phase 用 flow-state 记录状态和 evidence，不能只靠口头说明完成。

## 预设 / preset

quick/lite、standard、full 三档流程路由。它们决定要跑哪些 phase、review 强度和门禁严格度；quick/lite 仍包含 design、plan、worktree、review、commit。

## 门禁 / Gate

进入下一阶段前必须满足的检查。G1-G5 是硬门，G6 是业务闭环软门，G7 是数据完整性条件门（通用项目可软门，行业启用时可升级硬门）。

## G1-G7

G1 任务覆盖，G2 编译/Lint/安全/单测，G3 设计一致，G4 浏览器验证，G5 E2E 覆盖，G6 业务闭环，G7 数据完整性。每个门都要有命令、报告、截图、SQL 或人工 evidence。

## P0-P2

测试用例优先级。P0 是主链路阻断用例，P1 是重要支撑能力，P2 是可用性或低风险回归；standard/full 对不同优先级有不同通过率要求。

## 专家 / Expert

review 阶段的审查视角，例如架构、后端、前端、数据库、质量审计。专家不是角色扮演输出，而是按对应 prompt 和 verifier 查找风险。

## Evidence

证明某个声称成立的可复查材料，例如命令输出、测试报告、SQL 查询、截图、日志片段、flow-state 记录。没有 evidence 就不能声称完成。

## Iron Law

dev-flow 的验证铁律：没有运行验证命令就不能声称通过；不能跳过必须阶段；full 在 design 确认后按全阶段门禁执行。

## flow-state

每次 dev-flow 执行的状态文件，记录 phase 状态、checkpoint、evidence、阻塞原因和恢复点。它是恢复工作和审计完成度的真源。
