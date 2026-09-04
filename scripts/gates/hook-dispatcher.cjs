#!/usr/bin/env node
/**
 * gates hook-dispatcher：编辑期拦截（Claude Code / Codex hooks 协议）
 * 来源：泛化自 OSAT-X 主仓 hook-dispatcher + change-policy 路由。
 *
 * 注册方式（install --with-gates 写入项目 .claude/settings.json）：
 *   PreToolUse(Edit|Write|MultiEdit|Bash) -> node <skill>/scripts/gates/hook-dispatcher.cjs pre-tool
 *
 * 路由规则（gates.edit_hosts 开启时生效，未开启直接放行）：
 *   Edit/Write/MultiEdit：content 含 BOM → deny；含明文凭据 → deny；CRLF → warn
 *   Bash：git push 直推受保护分支 → deny（引导 push-verified）；其余放行
 *
 * 失败策略：内部异常一律放行（fail-open）——编辑期 hook 卡死比漏检更糟，
 * 兜底由 pre-commit / verify-change / pre-push 三层承担。
 *
 * stdin：hook payload JSON（{tool_name, tool_input}）
 * stdout（deny 时）：{hookSpecificOutput:{hookEventName:"PreToolUse",
 *   permissionDecision:"deny", permissionDecisionReason:"..."}}；exit 0 放行。
 */
'use strict';

const fs = require('node:fs');
const path = require('node:path');

const ROOT = process.cwd();
const EVENT = process.argv[2] || 'pre-tool';
const MAX_PAYLOAD_BYTES = 4 * 1024 * 1024;

function deny(reason) {
  process.stdout.write(JSON.stringify({
    hookSpecificOutput: {
      hookEventName: 'PreToolUse',
      permissionDecision: 'deny',
      permissionDecisionReason: `[dev-flow gates] ${reason}`,
    },
  }));
  process.exit(0);
}

function allow() { process.exit(0); }

function gatesEnabled() {
  const configPath = path.join(ROOT, '.dev-flow', 'config.md');
  if (!fs.existsSync(configPath)) return false;
  const fm = fs.readFileSync(configPath, 'utf8').match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!fm) return false;
  return /^\s*edit_hooks:\s*true\s*$/m.test(fm[1]);
}

function protectedBranches() {
  const set = new Set(['main', 'master']);
  const configPath = path.join(ROOT, '.dev-flow', 'config.md');
  if (fs.existsSync(configPath)) {
    const m = fs.readFileSync(configPath, 'utf8').match(/^\s*default_branch:\s*(\S+)/m);
    if (m) set.add(m[1].replace(/["']/g, ''));
  }
  return set;
}

const SENSITIVE_RULES = [
  [/-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----/, '内容含私钥'],
  [/\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b/, '内容含 JWT'],
  [/\b(?:password|api_?key|secret)\s*[:=]\s*["'][^\s"']{8,}["']/i, '内容含明文凭据'],
];

function checkWriteContent(content, filePath) {
  if (typeof content !== 'string') return;
  if (content.charCodeAt(0) === 0xFEFF) deny(`文件需 UTF-8 without BOM：${filePath}`);
  for (const [re, msg] of SENSITIVE_RULES) {
    if (re.test(content) && !/os\.environ|process\.env|getenv/i.test(content)) {
      deny(`${msg}（${filePath}）：请改用环境变量引用，勿写入仓库`);
    }
  }
}

function checkBashCommand(command) {
  if (typeof command !== 'string') return;
  // git push 直接推受保护分支（含冒号 refspec 形态）
  const m = command.match(/\bgit\s+push\s+(?:-[^\s]+\s+)*([^\s]+)\s+(?:(\S+):(\S+)|(\S+))?/);
  if (!m) return;
  const remote = m[1];
  if (remote === '--' || remote.startsWith('-')) return;
  const branches = protectedBranches();
  const dst = m[3] ? m[3].replace(/^refs\/heads\//, '') : (m[4] || '').replace(/^refs\/heads\//, '');
  if (dst && branches.has(dst)) {
    deny(`git push 直推受保护分支 ${dst} 被拦：请走 PR，或使用 scripts/gates/push-verified.sh（先离线门禁后推送）`);
  }
}

function main() {
  let payload = '';
  try {
    payload = fs.readFileSync(0, 'utf8'); // stdin
    if (payload.length > MAX_PAYLOAD_BYTES) return allow();
    const data = JSON.parse(payload);
    if (EVENT !== 'pre-tool' || !data.tool_name) return allow();
    if (!gatesEnabled()) return allow();
    const input = data.tool_input || {};
    if (['Edit', 'Write', 'MultiEdit'].includes(data.tool_name)) {
      const filePath = input.file_path || input.path || '';
      const contents = [input.content, input.new_string,
        ...(Array.isArray(input.edits) ? input.edits.map((e) => e && e.new_string) : [])].filter(Boolean);
      for (const c of contents) checkWriteContent(c, filePath);
      return allow();
    }
    if (data.tool_name === 'Bash') {
      checkBashCommand(input.command || '');
      return allow();
    }
    return allow();
  } catch {
    // payload 解析失败/非 JSON：放行（fail-open）
    return allow();
  }
}

main();
