#!/usr/bin/env node
/**
 * gates checker 共享运行时
 *
 * 统一 CLI 协议（所有 checker 一致）：
 *   node checkers/<name>.cjs --staged            # 检查 git 暂存区文件
 *   node checkers/<name>.cjs --base <sha>        # 检查 base..HEAD 变更文件
 *   node checkers/<name>.cjs --files a.md,b.md   # 检查指定文件
 *
 * 统一输出协议（stdout JSON 数组）：
 *   [{ severity: "FAIL"|"WARN"|"INFO", file, line, message }]
 * 退出码：0 = 无 FAIL；1 = 有 FAIL；2 = 配置缺失/前置不满足（跳过）
 */
'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');

function parseArgs(argv, extraSpec = {}) {
  const options = { files: [], staged: false, base: '', json: false };
  const extra = {};
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '--file') options.files.push(argv[++i] || '');
    else if (arg === '--files') options.files.push(...String(argv[++i] || '').split(','));
    else if (arg === '--staged') options.staged = true;
    else if (arg === '--base') options.base = argv[++i] || '';
    else if (arg === '--json') options.json = true;
    else if (arg === '--help' || arg === '-h') options.help = true;
    else if (extraSpec[arg]) {
      const spec = extraSpec[arg];
      const raw = argv[++i] || '';
      extra[spec.key] = spec.type === 'int' ? Number(raw) : raw;
    } else throw new Error(`未知参数：${arg}`);
  }
  if (options.staged && options.base) throw new Error('--staged 与 --base 不能同时使用');
  if (!options.staged && !options.base && options.files.length === 0) options.staged = true;
  options.files = [...new Set(options.files.map((f) => f.trim()).filter(Boolean))];
  return { options, extra };
}

function git(args, cwd = process.cwd()) {
  return execFileSync('git', args, { cwd, encoding: 'utf8', maxBuffer: 32 * 1024 * 1024 }).trim();
}

/** 收集目标文件（仓库相对路径，POSIX 分隔符） */
function collectFiles(options) {
  if (options.files.length > 0) {
    return options.files.map((f) => f.replace(/\\/g, '/'));
  }
  if (options.staged) {
    const out = git(['diff', '--cached', '--name-only', '--diff-filter=ACMR']);
    return out ? out.split(/\r?\n/) : [];
  }
  const out = git(['diff', '--name-only', options.base, 'HEAD', '--diff-filter=ACMR']);
  return out ? out.split(/\r?\n/).filter(Boolean) : [];
}

function readFileSafe(root, relPath, maxBytes = 20 * 1024 * 1024) {
  const abs = path.join(root, relPath);
  if (!fs.existsSync(abs) || !fs.statSync(abs).isFile()) return null;
  if (fs.statSync(abs).size > maxBytes) return null;
  return fs.readFileSync(abs, 'utf8');
}

/** 从 .dev-flow/config.md frontmatter 读一个顶层段落的 raw YAML 文本（轻量解析，无依赖） */
function readConfigSection(root, section) {
  const configPath = path.join(root, '.dev-flow', 'config.md');
  if (!fs.existsSync(configPath)) return null;
  const text = fs.readFileSync(configPath, 'utf8');
  const fm = text.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!fm) return null;
  const lines = fm[1].split(/\r?\n/);
  const start = lines.findIndex((l) => l === `${section}:` || l.startsWith(`${section}:`));
  if (start < 0) return null;
  const body = [];
  for (let i = start + 1; i < lines.length; i += 1) {
    const line = lines[i];
    if (/^\S/.test(line)) break;
    body.push(line);
  }
  return body.join('\n');
}

/** 从 raw YAML 段提取标量值：key: value 或 "key: value"（含注释剥离） */
function yamlScalar(sectionText, key) {
  if (!sectionText) return undefined;
  const m = sectionText.match(new RegExp(`^\\s*${key}:\\s*(.+)$`, 'm'));
  if (!m) return undefined;
  let value = m[1].trim();
  const hash = value.search(/(?<!&)#/);
  if (hash > 0) value = value.slice(0, hash).trim();
  return value.replace(/^["']|["']$/g, '');
}

function emit(findings, options, name) {
  const tagged = findings.map((f) => ({ checker: name, ...f }));
  process.stdout.write(`${JSON.stringify(tagged, null, options && options.json ? 2 : 0)}\n`);
  return tagged.some((f) => f.severity === 'FAIL') ? 1 : 0;
}

module.exports = { parseArgs, git, collectFiles, readFileSafe, readConfigSection, yamlScalar, emit };
