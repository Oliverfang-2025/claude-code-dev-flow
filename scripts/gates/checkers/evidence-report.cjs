#!/usr/bin/env node
/**
 * evidence-report：完成报告证据校验
 * 来源：泛化自 OSAT-X 主仓 checker-35（completion-evidence）。
 * 校验 .reports/completion/（可经 --reports-root 覆盖）下完成报告：
 *   1. 必须包含三列证据表（验证项 | 证据 | 结论）
 *   2. 证据列不允许 "TODO"/"待补"/空
 *   3. 结论列必须是 PASS/FAIL/BYPASS 之一（BYPASS 必须附原因）
 */
'use strict';

const path = require('node:path');
const fs = require('node:fs');
const { parseArgs, emit } = require('../lib/runtime.cjs');

const { options, extra } = parseArgs(process.argv.slice(2), {
  '--reports-root': { key: 'reportsRoot', type: 'string' },
});

const ROOT = process.cwd();
const HEADER_RE = /\|\s*(?:验证项|项目|检查项)\s*\|\s*证据\s*\|\s*(?:结论|状态|结果)\s*\|/;

function checkReport(relPath, text) {
  const findings = [];
  const lines = text.split(/\r?\n/);
  const headerIdx = lines.findIndex((l) => HEADER_RE.test(l));
  if (headerIdx < 0) {
    findings.push({ severity: 'FAIL', file: relPath, line: 0, message: '缺少三列证据表（验证项|证据|结论）' });
    return findings;
  }
  let dataRows = 0;
  for (let i = headerIdx + 2; i < lines.length; i += 1) {
    const line = lines[i];
    if (!/^\s*\|/.test(line)) break;
    const cells = line.split('|').map((c) => c.trim()).filter((c, idx, arr) => !(idx === 0 && c === '') && !(idx === arr.length - 1 && c === ''));
    if (cells.length < 3) continue;
    dataRows += 1;
    const [, evidence, verdict] = cells;
    const rowNo = i + 1;
    if (!evidence || /^(?:todo|待补|待验证|tbd|-)$/i.test(evidence)) {
      findings.push({ severity: 'FAIL', file: relPath, line: rowNo, message: `证据列为空/占位（第 ${rowNo} 行）` });
    }
    const v = (verdict || '').toUpperCase();
    if (!/^(?:PASS|FAIL|BYPASS\b)/.test(v)) {
      findings.push({ severity: 'FAIL', file: relPath, line: rowNo, message: `结论列必须为 PASS/FAIL/BYPASS（第 ${rowNo} 行）` });
    } else if (v.startsWith('BYPASS') && cells.join(' ').length < 20) {
      findings.push({ severity: 'FAIL', file: relPath, line: rowNo, message: `BYPASS 未附原因（第 ${rowNo} 行）` });
    }
  }
  if (dataRows === 0) {
    findings.push({ severity: 'FAIL', file: relPath, line: 0, message: '证据表无数据行' });
  }
  return findings;
}

function main() {
  if (options.help) {
    process.stdout.write('用法: node evidence-report.cjs [--reports-root .reports/completion]\n');
    process.exit(0);
  }
  const rootAbs = path.join(ROOT, extra.reportsRoot || path.join('.reports', 'completion'));
  if (!fs.existsSync(rootAbs)) process.exit(0); // 没有完成报告目录 = 无可校验对象
  const findings = [];
  for (const f of fs.readdirSync(rootAbs).filter((x) => /\.md$/i.test(x))) {
    const text = fs.readFileSync(path.join(rootAbs, f), 'utf8');
    findings.push(...checkReport(path.relative(ROOT, path.join(rootAbs, f)).replace(/\\/g, '/'), text));
  }
  process.exit(emit(findings, options, 'evidence-report'));
}

main();
