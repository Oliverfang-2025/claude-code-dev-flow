# 安全合规桥接层

dev-flow 不自研 SCA、SAST 或密钥扫描器。安全门禁通过 `.dev-flow/config.md` 的 `security.scan_tools` 桥接项目已选型的外部工具，并把结果纳入 G2 编译/质量门禁。

## 支持的工具类型

| 类型 | 推荐工具 | 目的 |
|------|----------|------|
| SCA | Trivy | 依赖漏洞、容器镜像、文件系统漏洞与部分 secret 扫描 |
| SAST | Semgrep | 代码模式扫描、框架误用、危险 API、注入风险 |
| Secrets | gitleaks | Git 历史与工作区密钥泄漏扫描 |

项目可以使用同类替代工具，但必须通过 `security.scan_tools.<tool>.command` 暴露为可复跑命令。

## 配置方式

```yaml
security:
  scan_tools:
    trivy:
      type: sca
      command: "trivy fs --scanners vuln,secret --severity HIGH,CRITICAL --exit-code 1 --format sarif --output .reports/security/trivy.sarif ."
      report: ".reports/security/trivy.sarif"
    semgrep:
      type: sast
      command: "semgrep scan --config auto --error --sarif --output .reports/security/semgrep.sarif"
      report: ".reports/security/semgrep.sarif"
    gitleaks:
      type: secrets
      command: "gitleaks detect --source . --redact --exit-code 1 --report-format sarif --report-path .reports/security/gitleaks.sarif"
      report: ".reports/security/gitleaks.sarif"
```

运行：

```bash
python scripts/dev_flow_security_gate.py --config .dev-flow/config.md
```

未配置 `security.scan_tools` 时，命令输出 WARN 并以 0 退出，表示安全桥接未启用，不伪装为已扫描通过。

## 门禁语义

- 配置了扫描工具：任一工具返回非 0，security-gate 返回非 0，G2 不通过。
- 未配置扫描工具：security-gate 输出 WARN/SKIP，G2 可继续，但 PR evidence 必须说明未接入原因。
- 工具不可用、命令拼写错误、报告路径不可写：视为工具失败，不得改成跳过。
- 临时豁免必须记录负责人、过期时间、漏洞编号或风险接受依据。

## 结果归档

推荐将 SARIF、JSON 或文本报告输出到 `.reports/security/`：

| 工具 | 建议报告 |
|------|----------|
| Trivy | `.reports/security/trivy.sarif` |
| Semgrep | `.reports/security/semgrep.sarif` |
| gitleaks | `.reports/security/gitleaks.sarif` |

报告中不得包含明文 token、密码、私钥或完整连接串。工具支持 redaction 时必须启用。
