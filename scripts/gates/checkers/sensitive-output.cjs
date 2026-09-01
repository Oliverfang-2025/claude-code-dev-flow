#!/usr/bin/env node
/**
 * sensitive-output：敏感信息扫描
 * 来源：泛化自 OSAT-X 主仓 checker-41（sensitive-output-scan）。
 * 扫描变更中的文本文件，阻止凭据/JWT/Cookie/私钥/数据库连接串进入仓库。
 * 诊断只输出文件、行号和类别，绝不回显命中值。
 */
'use strict';

const { parseArgs, collectFiles, readFileSafe, emit } = require('../lib/runtime.cjs');

const { options } = parseArgs(process.argv.slice(2));

// 跳过 dev-flow 自身安装目录（含安全规则正则文本，会自指误报；上游内容不属项目产物）
const SKIP_PATH_RE = /(?:^|\/)(?:\.git|node_modules|target|dist|coverage|\.claude\/skills\/dev-flow)(?:\/|$)/i;
const TEXT_RE = /\.(cjs|conf|css|env|html|java|js|json|jsonl|log|md|mjs|pem|properties|ps1|py|sh|sql|ts|tsx|txt|vue|xml|ya?ml)$/i;

// 规则：[类别, 正则]。命中行只报类别与行号，不回显内容。
const RULES = [
  ['private-key', /-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----/],
  ['jwt', /\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b/],
  ['password-assign', /\b(?:password|passwd|pwd)\s*[:=]\s*["']?[^\s"'{}$]{6,}/i],
  ['secret-assign', /\b(?:api_?key|secret|token|access_?key)\s*[:=]\s*["']?[A-Za-z0-9_\-]{16,}/i],
  ['conn-string-with-cred', /[a-z+]+:\/\/[^\s/:@]+:[^\s/:@]{4,}@[^\s]+/i],
  ['cookie-header', /\bcookie\s*[:=]\s*["']?(?:session|token|auth)=/i],
];
// 误报豁免：环境变量名引用、占位符模板、从环境变量读取的标准写法
const EXEMPT_RE = /\$\{|\{\{|\$\(|<password>|__PLACEHOLDER__|password_env|example|your[-_]password|os\.environ|process\.env|getenv|System\.getenv/i;

function main() {
  if (options.help) {
    process.stdout.write('用法: node sensitive-output.cjs [--staged|--base <sha>|--files a,b]\n');
    process.exit(0);
  }
  const findings = [];
  for (const file of collectFiles(options)) {
    if (SKIP_PATH_RE.test(file) || !TEXT_RE.test(file)) continue;
    const text = readFileSafe(process.cwd(), file);
    if (!text) continue;
    const lines = text.split(/\r?\n/);
    for (let i = 0; i < lines.length; i += 1) {
      const line = lines[i];
      for (const [kind, re] of RULES) {
        if (re.test(line) && !EXEMPT_RE.test(line)) {
          findings.push({
            severity: 'FAIL',
            file,
            line: i + 1,
            message: `疑似敏感信息（${kind}）：命中第 ${i + 1} 行，内容不回显，请人工确认并移出仓库`,
          });
          break; // 每行只报一次
        }
      }
    }
  }
  process.exit(emit(findings, options, 'sensitive-output'));
}

main();
