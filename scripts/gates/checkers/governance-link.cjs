#!/usr/bin/env node
/**
 * governance-link：治理文档死链检查
 * 来源：泛化自 OSAT-X 主仓 checker-28（ref-integrity）。
 * 检查变更（或 --roots 指定目录全量）中 markdown 的相对链接/图片引用目标是否存在。
 * 外部 http(s) 链接、纯锚点（#xxx）、mailto: 不检查。
 */
'use strict';

const path = require('node:path');
const fs = require('node:fs');
const { parseArgs, collectFiles, readFileSafe, emit } = require('../lib/runtime.cjs');

const { options, extra } = parseArgs(process.argv.slice(2), {
  '--roots': { key: 'roots', type: 'string' },
});

const ROOT = process.cwd();
const MD_RE = /\.mdx?$/i;

function linkTargets(markdown) {
  const targets = [];
  for (const m of markdown.matchAll(/!?\[[^\]]*\]\(([^)\s]+)[^)]*\)/g)) targets.push(m[1]);
  return targets;
}

function checkFile(relPath) {
  const findings = [];
  const text = readFileSafe(ROOT, relPath);
  if (text === null) return findings;
  for (const raw of linkTargets(text)) {
    if (/^(https?:|mailto:|ftp:|data:)/i.test(raw) || raw.startsWith('#')) continue;
    const target = decodeURIComponent(raw.split('#')[0]);
    if (!target || /^[a-z]+:\/\//i.test(target)) continue;
    const abs = path.resolve(path.dirname(path.join(ROOT, relPath)), target);
    if (!fs.existsSync(abs)) {
      findings.push({
        severity: 'FAIL',
        file: relPath,
        line: 0,
        message: `死链：引用目标不存在 -> ${raw}`,
      });
    }
  }
  return findings;
}

function expandRoots() {
  const files = [];
  for (const root of String(extra.roots || '').split(',').map((r) => r.trim()).filter(Boolean)) {
    if (MD_RE.test(root)) { files.push(root.replace(/\\/g, '/')); continue; }
    const abs = path.join(ROOT, root);
    if (!fs.existsSync(abs)) continue;
    (function walk(dir) {
      for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
        const p = path.join(dir, entry.name);
        if (entry.isDirectory()) {
          if (entry.name === '.git' || entry.name === 'node_modules') continue;
          walk(p);
        } else if (MD_RE.test(entry.name)) {
          files.push(path.relative(ROOT, p).replace(/\\/g, '/'));
        }
      }
    })(abs);
  }
  return files;
}

function main() {
  if (options.help) {
    process.stdout.write('用法: node governance-link.cjs [--staged|--base <sha>|--files a.md] [--roots docs,README.md]\n');
    process.exit(0);
  }
  const files = extra.roots ? expandRoots() : collectFiles(options).filter((f) => MD_RE.test(f));
  const findings = files.flatMap(checkFile);
  process.exit(emit(findings, options, 'governance-link'));
}

main();
