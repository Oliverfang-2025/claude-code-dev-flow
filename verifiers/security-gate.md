# Security Gate — 外部安全扫描桥接

> 本 gate 只编排外部工具，不替代专门的安全评审。工具选型、规则集和误报处置由项目维护。

## 触发位置

- Phase 06 implement：涉及依赖、接口、鉴权、文件上传、反序列化、SQL、命令执行、CI/CD 时必须运行。
- Phase 07 code-review：安全审查视角引用本 gate 的扫描结果。
- Phase 08 merge-verify / 11 commit：合并与提交时可在 CI 中复跑。
- CI G2：通过 `DEVFLOW_SECURITY_GATE` 或 `python scripts/dev_flow_security_gate.py --config .dev-flow/config.md` 接入。

## Step 1: 读取配置

从 `.dev-flow/config.md` 读取：

```yaml
security:
  scan_tools:
    <tool-name>:
      type: sca | sast | secrets | custom
      command: "<可复跑命令>"
      report: "<报告路径，可选>"
      enabled: true
```

未配置 `security.scan_tools` 时输出 WARN/SKIP，不阻断流程，但 evidence 必须写明未接入原因。

## Step 2: 执行安全扫描

推荐统一入口：

```bash
python scripts/dev_flow_security_gate.py --config .dev-flow/config.md
```

也可以按配置逐条运行命令，但必须保留原始退出码和报告路径。

## 推荐工具命令

| 工具 | 类型 | 示例命令 |
|------|------|----------|
| Trivy | SCA | `trivy fs --scanners vuln,secret --severity HIGH,CRITICAL --exit-code 1 --format sarif --output .reports/security/trivy.sarif .` |
| Semgrep | SAST | `semgrep scan --config auto --error --sarif --output .reports/security/semgrep.sarif` |
| gitleaks | Secrets | `gitleaks detect --source . --redact --exit-code 1 --report-format sarif --report-path .reports/security/gitleaks.sarif` |

## 判定规则

| 结果 | 判定 |
|------|------|
| 工具全部 exit 0 | security-gate passed |
| 任一工具 exit 非 0 | Critical，G2 不通过 |
| 工具未安装或命令不存在 | Critical，按扫描失败处理 |
| `security.scan_tools` 未配置 | WARN/SKIP，零侵入；不得写成 passed |
| 发现密钥泄漏 | Critical，必须撤销/轮换密钥并清理历史或记录合规豁免 |
| 发现 HIGH/CRITICAL 漏洞 | Critical，修复、升级、隔离或记录限期豁免 |

## 输出 evidence

```markdown
## Security Gate

| Tool | Type | Exit | Report | Verdict |
|------|------|------|--------|---------|
| trivy | sca | 0 | .reports/security/trivy.sarif | passed |
| semgrep | sast | 1 | .reports/security/semgrep.sarif | blocked |
| gitleaks | secrets | 0 | .reports/security/gitleaks.sarif | passed |

Verdict: passed | skipped-with-warn | blocked
```

如果跳过，必须写：

- 未配置原因
- 当前风险
- 计划接入时间或负责人
