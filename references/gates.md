# Gates 执行保障层

> 来源：泛化自 OSAT-X 主仓四层门禁体系（编辑期 hooks → checker 静态检查 → verify-change 内核 → push 门禁）。
> 定位：13-phase 流程是「提示词自律」，gates 是「工具层强制」。两者互补：流程管方向，门禁管底线。

## 设计原则

| 原则 | 说明 |
|------|------|
| 默认全关 | 不配置 `gates:` 段时零侵入，dev-flow 行为与 v2 一致 |
| fail-open（编辑期） | hook-dispatcher 内部异常一律放行——编辑期卡死比漏检更糟；兜底由 commit/push 层承担 |
| fail-closed（提交/推送层） | checker 与 pre-push 失败即阻断，不允许静默跳过 |
| 证据落盘 | verify-change 每次运行写 `.dev-flow/evidence/run-*.json`（保留 20 份），可追溯 |
| 指纹缓存 | 输入（profile+变更集+checker 版本）不变且上次 PASS → CACHED，秒级复跑 |

## 四层门禁总览

| 层 | 时机 | 组件 | 失败行为 |
|----|------|------|---------|
| L1 编辑期 | PreToolUse（Edit/Write/Bash） | `scripts/gates/hook-dispatcher.cjs` | deny 该次工具调用（fail-open） |
| L2 静态检查 | 手动 / verify-change 调度 | `scripts/gates/checkers/*.cjs` | FAIL 退出码 1 |
| L3 验证内核 | commit 前 / delivery / push 前 | `scripts/gates/verify-change.cjs --profile <p>` | FAIL 退出码 1 |
| L4 推送 | git push | `hooks/pre-push` + `scripts/gates/push-verified.sh` | 阻断 push |

## 启用方式

```bash
# 安装时一并注册（推荐）
bash <(curl -s .../install.sh) --with-gates
# 或已安装项目补装
bash .claude/skills/dev-flow/scripts/install.sh --with-gates
```

`--with-gates` 做三件事：部署 `.githooks/pre-push`（追加式，不动既有 hook）、把 PreToolUse 条目幂等合并进 `.claude/settings.json`、提示 doctor 验证。

再在 `.dev-flow/config.md` 开启：

```yaml
gates:
  edit_hooks: true
  verify_change: true
  push_gate: true
  checkers:            # 可选，缺省全启用
    - sensitive-output
    - integration-hygiene
    - worktree-ownership
    - governance-link
    - config-drift
    - evidence-report
  custom_checks:       # 项目扩展点
    - { id: backend-compile, command: "mvn -q compile", profile: delivery }
```

## 内置 checker（6 个）

| checker | 检查什么 | 对应 OSAT-X 主仓来源 |
|---------|---------|---------------------|
| `sensitive-output` | 凭据/JWT/私钥/带密码连接串进入仓库（诊断不回显命中值） | checker-41 |
| `integration-hygiene` | 默认测试套件触达真实外部端点（live/integration 标识豁免） | checker-40 |
| `worktree-ownership` | 受保护分支直改代码（纯文档 WARN） | checker-43 |
| `governance-link` | markdown 相对链接死链（`--roots` 支持全量模式） | checker-28 |
| `config-drift` | config 必填键/占位值 + flow-state 引用文档存在性 | checker-29 |
| `evidence-report` | `.reports/completion/` 完成报告三列证据表（BYPASS 须附原因） | checker-35 |

统一 CLI：`node <checker>.cjs --staged | --base <sha> | --files a,b [--json]`；
输出 JSON 数组 `[{checker, severity: FAIL|WARN|INFO, file, line, message}]`；
退出码 0=无 FAIL / 1=有 FAIL / 2=前置不满足。

## verify-change profile 路由

| profile | checker 集 | governance-link 范围 | custom_checks | ref-guard | 典型时机 |
|---------|-----------|---------------------|---------------|-----------|---------|
| dev | sensitive-output | 变更文件 | ✗ | ✗ | 编辑中快速反馈 |
| commit | 全部 6 个 | 变更文件 | ✗ | ✗ | commit 前 / pre-commit 增强 |
| delivery | 全部 6 个 | `--roots` 全量（docs,README.md） | ✓（profile 匹配 delivery/all） | ✗ | 合并/交付前 |
| push | 全部 6 个 | 全量 | ✓（匹配 push/all） | ✓ | 推送前（push-verified 自动调用） |

```bash
node scripts/gates/verify-change.cjs --profile commit          # 文本输出
node scripts/gates/verify-change.cjs --profile delivery --json # 机器可读
node scripts/gates/verify-change.cjs --profile dev --no-cache  # 强制重跑
```

ref-guard：push profile 时，若当前分支是受保护分支（main/master + `project.default_branch`）且有未推送提交 → FAIL，引导走 PR。

## push 两步走

```bash
# 不直推：先离线门禁（verify-change --profile push），全绿才真 push
bash scripts/gates/push-verified.sh origin feature/xxx
```

`hooks/pre-push` 是最后一道（防绕过 push-verified）：远程 ref 指向受保护分支即阻断（删远程分支只警告）。安装后 git push 直接打 main 会收到明确指引。

## 编辑期拦截明细（hook-dispatcher）

| 工具 | 触发条件 | 动作 |
|------|---------|------|
| Edit/Write/MultiEdit | content 以 BOM 开头 | deny（要求 UTF-8 without BOM） |
| Edit/Write/MultiEdit | content 含私钥/JWT/明文凭据（环境变量读取写法豁免） | deny |
| Bash | `git push` 目标为受保护分支（含 `src:dst` refspec） | deny（引导 push-verified/PR） |

注册位置：项目 `.claude/settings.json` 的 `PreToolUse`（`register-hooks.cjs` 幂等合并，command 为绝对路径）。

## doctor 集成

`gates:` 段任一开关开启时，doctor 额外检查：node 可用、`checkers` 引用的脚本存在、`custom_checks` 每项 id/command 非空且 profile 合法。

## 与 13-phase 的接线

- phase 06 implement：编辑期拦截实时生效（无需文档动作）
- phase 10 verify：业务闭环走查前建议跑 `verify-change --profile delivery`
- phase 11 commit：完成摘要提示 push 走 `push-verified.sh`；pre-push 兜底

## 豁免

- 单次绕过编辑拦截：无（编辑期 fail-open 已保证不误伤）
- checker 误报：`.dev-flow/config.md` 的 `gates.checkers` 移除该项（会失去该维度防护，建议先修根因）
- push 门禁：走 PR 合并；确需直推（个人仓单人开发等）删除 `.githooks/pre-push` 并自行承担风险

## 相关

- 安装与升级：README「安装矩阵」「升级」
- 配置 schema：`.dev-flow.config.example.md` gates 段
- 迁移：`docs/migration-guide-v2-to-v3.md`
