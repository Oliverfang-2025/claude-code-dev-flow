#!/usr/bin/env node
/**
 * dev-flow 需求池一致性对账器（只读、零依赖）
 * 泛化自 OSAT-X 主仓 check-pool.cjs（v2，四项核心对账）。
 *
 * 用法（在项目根执行）:
 *   node .claude/skills/dev-flow/modules/requirements/check-pool.cjs [--json]
 *   REQ_POOL_DIR=<dir> node check-pool.cjs   # 自定义池目录
 *
 * 对账项：
 *   A. REQ 目录 <-> README 看板行 双向一致
 *   B. next-id.txt > 池内最大 REQ 号，且格式合法
 *   C. STATUS.md 事件日志结构合法（event_type/状态值/seq 递增/至少一条 state+spec）
 *   D. PRD 镜像状态 vs STATUS 最新事件一致（漂移 WARN，以 STATUS 为准）
 * 退出码：0 = 一致；1 = 有 FAIL。
 */
'use strict';

const fs = require('node:fs');
const path = require('node:path');

const args = process.argv.slice(2);
const JSON_MODE = args.includes('--json');
const REQ_DIR = process.env.REQ_POOL_DIR
  || path.join(process.cwd(), 'requirements');

const DELIVERY_STATES = new Set(['待处理', 'PRD评审中', '计划中', '修复中', '待验收', '待返工', '阻塞', '已修复', '已废弃']);
const SPEC_STATES = new Set(['DRAFT', 'AC_PENDING', 'READY', 'RETIRED']);
const ITEM_TYPES = new Set(['EPIC', 'FEATURE', 'TASK', 'BUG']);
const EVENT_TYPES = new Set(['state', 'spec', 'reconcile', 'note', 'lock']);

const findings = [];
const fail = (msg) => findings.push({ severity: 'FAIL', message: msg });
const warn = (msg) => findings.push({ severity: 'WARN', message: msg });

function read(file) {
  try { return fs.readFileSync(file, 'utf8'); } catch { return null; }
}

function meta(text, key) {
  const m = text && text.match(new RegExp(`^- \\*\\*${key}\\*\\*: (.+)$`, 'm'));
  return m ? m[1].trim() : null;
}

function listReqDirs() {
  if (!fs.existsSync(REQ_DIR)) return [];
  return fs.readdirSync(REQ_DIR, { withFileTypes: true })
    .filter((e) => e.isDirectory() && !e.name.startsWith('_') && !e.name.startsWith('.'))
    .map((e) => e.name)
    .filter((name) => /^REQ-\d{3,}-.+$/.test(name))
    .sort();
}

function parseBoardRows(readme) {
  const rows = new Map();
  if (!readme) return rows;
  const begin = readme.indexOf('<!-- BOARD:BEGIN -->');
  const end = readme.indexOf('<!-- BOARD:END -->');
  const seg = begin >= 0 && end > begin ? readme.slice(begin, end) : readme;
  for (const m of seg.matchAll(/^\|\s*\[(REQ-\d{3,})\]\([^)]*\)\s*\|/gm)) {
    rows.set(m[1], true);
  }
  return rows;
}

function parseStatusEvents(text) {
  const events = [];
  for (const line of (text || '').split(/\r?\n/)) {
    const m = line.match(/^\|\s*(\d+)\s*\|([^|]+)\|([^|]+)\|([^|]*)\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|$/);
    if (m) {
      events.push({
        seq: Number(m[1]), eventType: m[3].trim(), from: m[4].trim(),
        to: m[5].trim(), actor: m[6].trim(), reason: m[7].trim(),
      });
    }
  }
  return events;
}

function latest(events, type) {
  const filtered = events.filter((e) => e.eventType === type);
  return filtered.length ? filtered[filtered.length - 1] : null;
}

function main() {
  if (!fs.existsSync(REQ_DIR)) {
    fail(`需求池目录不存在：${REQ_DIR}（先跑 init-pool.sh，或确认 REQ_POOL_DIR）`);
    return report();
  }
  const dirs = listReqDirs();
  const readme = read(path.join(REQ_DIR, 'README.md'));
  if (!readme) fail('README.md 缺失（看板镜像）');
  if (readme && !readme.includes('<!-- BOARD:END -->')) fail('README 缺 BOARD:END 锚点');

  // A. 目录 <-> 看板
  const board = parseBoardRows(readme);
  for (const dir of dirs) {
    const id = dir.match(/^(REQ-\d{3,})-/)[1];
    if (!board.has(id)) fail(`A: 目录 ${dir} 未在 README 看板登记`);
  }
  for (const id of board.keys()) {
    if (!dirs.some((d) => d.startsWith(`${id}-`))) fail(`A: 看板行 ${id} 无对应目录`);
  }

  // B. next-id
  const nextRaw = read(path.join(REQ_DIR, '_meta', 'next-id.txt'));
  if (nextRaw === null) fail('B: _meta/next-id.txt 缺失');
  else {
    const n = Number(nextRaw.trim());
    if (!Number.isInteger(n) || n < 1) fail('B: next-id.txt 非法（须为正整数）');
    else {
      const maxId = dirs.reduce((acc, d) => Math.max(acc, Number(d.match(/^REQ-(\d{3,})-/)[1])), 0);
      if (n <= maxId) fail(`B: next-id(${n}) 不大于池内最大 ID(${maxId})，存在重号风险`);
    }
  }

  // C/D. 逐 REQ 结构与镜像
  for (const dir of dirs) {
    const id = dir.match(/^(REQ-\d{3,})-/)[1];
    const prdText = read(path.join(REQ_DIR, dir, 'PRD.md'));
    const statusText = read(path.join(REQ_DIR, dir, 'STATUS.md'));
    if (!prdText) { fail(`C: ${id} 缺 PRD.md`); continue; }
    if (!statusText) { fail(`C: ${id} 缺 STATUS.md`); continue; }

    const type = meta(prdText, '条目类型');
    if (type && !ITEM_TYPES.has(type)) fail(`C: ${id} 条目类型非法：${type}`);

    const events = parseStatusEvents(statusText);
    if (events.length === 0) { fail(`C: ${id} STATUS 无结构化事件`); continue; }
    let seqOk = true;
    events.forEach((e, i) => {
      if (e.seq !== i + 1) seqOk = false;
      if (!EVENT_TYPES.has(e.eventType)) fail(`C: ${id} 事件类型非法：${e.eventType}`);
    });
    if (!seqOk) fail(`C: ${id} STATUS seq 不连续`);
    const lastState = latest(events, 'state');
    const lastSpec = latest(events, 'spec');
    if (!lastState) fail(`C: ${id} 无 state 事件（交付状态缺失）`);
    if (!lastSpec) fail(`C: ${id} 无 spec 事件（规格状态缺失）`);
    if (lastState && !DELIVERY_STATES.has(lastState.to)) fail(`C: ${id} 交付状态非法：${lastState.to}`);
    if (lastSpec && !SPEC_STATES.has(lastSpec.to)) fail(`C: ${id} 规格状态非法：${lastSpec.to}`);

    // D. 镜像一致性
    if (lastSpec) {
      const prdSpec = meta(prdText, '规格状态');
      if (prdSpec && prdSpec !== lastSpec.to) {
        warn(`D: ${id} PRD 规格状态镜像（${prdSpec}）与 STATUS（${lastSpec.to}）漂移，以 STATUS 为准`);
      }
      const statusHead = meta(statusText, '当前规格状态');
      if (statusHead && !statusHead.startsWith(lastSpec.to)) {
        warn(`D: ${id} STATUS 头部派生字段未随事件更新（${statusHead} ≠ ${lastSpec.to}）`);
      }
    }
  }
  return report();
}

function report() {
  const hasFail = findings.some((f) => f.severity === 'FAIL');
  if (JSON_MODE) {
    process.stdout.write(`${JSON.stringify({ ok: !hasFail, findings }, null, 2)}\n`);
  } else {
    for (const f of findings) process.stdout.write(`[${f.severity}] ${f.message}\n`);
    process.stdout.write(`\ncheck-pool: ${hasFail ? 'FAIL' : 'PASS'}（${findings.filter((f) => f.severity === 'FAIL').length} FAIL / ${findings.filter((f) => f.severity === 'WARN').length} WARN）\n`);
  }
  process.exit(hasFail ? 1 : 0);
}

main();
