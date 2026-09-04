#!/usr/bin/env node
/**
 * register-hooks：把 gates hook-dispatcher 幂等注册进项目 .claude/settings.json
 * 用法：node register-hooks.cjs <settings.json 路径> <skill 安装目录>
 *
 * 合并策略：
 *   - 只追加 PreToolUse 条目，不覆盖既有 hooks（同 matcher 已存在同 command 则跳过）
 *   - 保留 settings.json 其余键原样；文件不存在则创建最小结构
 *   - command 使用绝对路径（写入前确认文件存在）
 */
'use strict';

const fs = require('node:fs');
const path = require('node:path');

const [settingsPathRaw, skillDirRaw] = process.argv.slice(2);
if (!settingsPathRaw || !skillDirRaw) {
  process.stderr.write('用法: node register-hooks.cjs <settings.json> <skill-dir>\n');
  process.exit(2);
}

const settingsPath = path.resolve(settingsPathRaw);
const dispatcher = path.resolve(skillDirRaw, 'scripts', 'gates', 'hook-dispatcher.cjs');
if (!fs.existsSync(dispatcher)) {
  process.stderr.write(`dispatcher 不存在：${dispatcher}\n`);
  process.exit(2);
}

const command = `node "${dispatcher}" pre-tool`;
const sessionStart = `bash "${path.resolve(skillDirRaw, 'hooks', 'session-start')}"`;

let settings = {};
if (fs.existsSync(settingsPath)) {
  settings = JSON.parse(fs.readFileSync(settingsPath, 'utf8'));
}
settings.hooks = settings.hooks || {};
const entries = (settings.hooks.PreToolUse = settings.hooks.PreToolUse || []);

const matchers = [
  'Edit|Write|MultiEdit',
  'Bash',
];
let added = 0;
for (const matcher of matchers) {
  const exists = entries.some((e) => e.matcher === matcher
    && Array.isArray(e.hooks)
    && e.hooks.some((h) => h.command === command));
  if (exists) continue;
  entries.push({
    matcher,
    hooks: [{ type: 'command', command, timeout: 10 }],
  });
  added += 1;
}

// SessionStart bootstrap 重注入（startup|clear|compact——compact 后流程状态丢失的钩子点）
const ssEntries = (settings.hooks.SessionStart = settings.hooks.SessionStart || []);
const ssExists = ssEntries.some((e) => e.matcher === 'startup|clear|compact'
  && Array.isArray(e.hooks)
  && e.hooks.some((h) => h.command === sessionStart));
if (!ssExists) {
  ssEntries.push({
    matcher: 'startup|clear|compact',
    hooks: [{ type: 'command', command: sessionStart, timeout: 10 }],
  });
  added += 1;
}

fs.mkdirSync(path.dirname(settingsPath), { recursive: true });
fs.writeFileSync(settingsPath, `${JSON.stringify(settings, null, 2)}\n`);
process.stdout.write(added > 0
  ? `已注册 ${added} 个 PreToolUse 条目 -> ${settingsPath}`
  : `PreToolUse 条目已存在，无需变更 -> ${settingsPath}`);
process.exit(0);
