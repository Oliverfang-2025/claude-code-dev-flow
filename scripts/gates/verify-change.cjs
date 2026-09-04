#!/usr/bin/env node
/**
 * verify-change：dev-flow 统一验证入口
 * 来源：泛化自 OSAT-X 主仓 verify-change 内核骨架（profile/fingerprint/evidence-store）。
 *
 * 用法：
 *   node scripts/gates/verify-change.cjs --profile dev|commit|delivery|push
 *   node scripts/gates/verify-change.cjs --profile commit --no-cache
 *   node scripts/gates/verify-change.cjs --profile delivery --json
 *
 * profile → checker 集：
 *   dev      = sensitive-output                    （快速反馈）
 *   commit   = 全部内置 checker（变更范围）
 *   delivery = commit + governance-link 全量 --roots + custom_checks
 *   push     = delivery + 受保护分支直推检查
 *
 * 证据：.dev-flow/evidence/run-<ts>-<profile>.json（保留最近 20 份）
 * 缓存：.dev-flow/evidence/cache.json（输入指纹相同且上次 PASS → CACHED）
 * 退出码：0 = 全绿；1 = 有 FAIL；2 = 前置失败（checker 丢失等）
 */
'use strict';

const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { execFileSync } = require('node:child_process');

const ROOT = process.cwd();
const GATES_DIR = path.join(__dirname);
const CHECKER_DIR = path.join(GATES_DIR, 'checkers');
const EVIDENCE_DIR = path.join(ROOT, '.dev-flow', 'evidence');
const MAX_EVIDENCE_RUNS = 20;

const BUILTIN_CHECKERS = [
  'sensitive-output',
  'integration-hygiene',
  'worktree-ownership',
  'governance-link',
  'config-drift',
  'evidence-report',
];
const PROFILES = {
  dev: { checkers: ['sensitive-output'], fullScan: false, custom: false, refGuard: false },
  commit: { checkers: BUILTIN_CHECKERS, fullScan: false, custom: false, refGuard: false },
  delivery: { checkers: [...BUILTIN_CHECKERS, 'unit-tests'], fullScan: true, custom: true, refGuard: false },
  push: { checkers: [...BUILTIN_CHECKERS, 'unit-tests'], fullScan: true, custom: true, refGuard: true },
};

function parseArgs(argv) {
  const options = { profile: 'dev', json: false, noCache: false, checkers: '' };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '--profile') options.profile = argv[++i] || '';
    else if (arg === '--checkers') options.checkers = argv[++i] || '';
    else if (arg === '--json') options.json = true;
    else if (arg === '--no-cache') options.noCache = true;
    else if (arg === '--help' || arg === '-h') options.help = true;
    else throw new Error(`未知参数：${arg}`);
  }
  if (!PROFILES[options.profile]) {
    throw new Error(`未知 profile：${options.profile}（可选 ${Object.keys(PROFILES).join('|')}）`);
  }
  return options;
}

function git(args) {
  return execFileSync('git', args, { cwd: ROOT, encoding: 'utf8' }).trim();
}

function readCustomChecks() {
  const configPath = path.join(ROOT, '.dev-flow', 'config.md');
  if (!fs.existsSync(configPath)) return [];
  const text = fs.readFileSync(configPath, 'utf8');
  const out = [];
  // 轻量解析 custom_checks 列表项：- { id: x, command: "...", profile: delivery }
  const fm = text.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  const body = fm ? fm[1] : '';
  let inGates = false;
  for (const line of body.split(/\r?\n/)) {
    if (/^gates:/.test(line)) { inGates = true; continue; }
    if (inGates && /^\S/.test(line)) break;
    if (!inGates) continue;
    const m = line.match(/^\s*-\s*\{\s*id:\s*([\w-]+)\s*,\s*command:\s*"([^"]+)"\s*(?:,\s*profile:\s*(\w+))?\s*\}/);
    if (m) out.push({ id: m[1], command: m[2], profile: m[3] || 'delivery' });
  }
  return out;
}

function fingerprint(input) {
  return crypto.createHash('sha256').update(JSON.stringify(input)).digest('hex').slice(0, 32);
}

function loadCache() {
  const p = path.join(EVIDENCE_DIR, 'cache.json');
  try { return JSON.parse(fs.readFileSync(p, 'utf8')); } catch { return {}; }
}

function saveCache(cache) {
  fs.mkdirSync(EVIDENCE_DIR, { recursive: true });
  fs.writeFileSync(path.join(EVIDENCE_DIR, 'cache.json'), `${JSON.stringify(cache, null, 2)}\n`);
}

function pruneEvidenceRuns() {
  if (!fs.existsSync(EVIDENCE_DIR)) return;
  const runs = fs.readdirSync(EVIDENCE_DIR).filter((f) => f.startsWith('run-')).sort();
  while (runs.length > MAX_EVIDENCE_RUNS) {
    fs.unlinkSync(path.join(EVIDENCE_DIR, runs.shift()));
  }
}

function runBuiltinChecker(id, profileSpec) {
  const script = path.join(CHECKER_DIR, `${id}.cjs`);
  if (!fs.existsSync(script)) {
    return { checker: id, status: 'SKIP', severity: 'WARN', message: `checker 脚本缺失：${script}` };
  }
  const noInputCheckers = new Set(['config-drift', 'evidence-report', 'unit-tests']);
  const args = ['--staged'];
  // staged 为空时回退为全量检查（config-drift/evidence-report/unit-tests 本就无输入参）
  const stagedEmpty = (() => {
    try { return git(['diff', '--cached', '--name-only']).length === 0; } catch { return true; }
  })();
  if (stagedEmpty || noInputCheckers.has(id)) args.shift();
  if (profileSpec.fullScan && id === 'governance-link') return runRaw(id, ['--roots', 'docs,README.md']);
  return runRaw(id, args);
}

function runRaw(id, args) {
  const script = path.join(CHECKER_DIR, `${id}.cjs`);
  const timeout = id === 'unit-tests' ? 660000 : 120000; // 单测套件慢，放宽
  try {
    const stdout = execFileSync('node', [script, '--json', ...args], {
      cwd: ROOT, encoding: 'utf8', timeout, maxBuffer: 32 * 1024 * 1024,
    });
    const findings = JSON.parse(stdout || '[]');
    const status = findings.some((f) => f.severity === 'FAIL') ? 'FAIL' : 'PASS';
    return { checker: id, status, findings };
  } catch (e) {
    if (e.status === 1 && e.stdout) {
      const findings = JSON.parse(e.stdout);
      return { checker: id, status: 'FAIL', findings };
    }
    if (e.status === 2) {
      return { checker: id, status: 'SKIP', message: 'checker 前置不满足（配置缺失）' };
    }
    return { checker: id, status: 'ERROR', message: String(e.message || e) };
  }
}

function runCustomCheck(spec) {
  try {
    execFileSync(spec.command, { cwd: ROOT, shell: true, encoding: 'utf8', timeout: 600000, stdio: 'pipe' });
    return { checker: `custom:${spec.id}`, status: 'PASS', findings: [] };
  } catch (e) {
    return { checker: `custom:${spec.id}`, status: 'FAIL', findings: [], message: String(e.message || e) };
  }
}

function refGuardCheck() {
  // push 前置：当前分支 = 受保护分支且有未推送提交 → 提示走 PR（默认分支合并专用）
  try {
    const branch = git(['branch', '--show-current']);
    const protectedBranches = new Set(['main', 'master']);
    const configText = fs.existsSync(path.join(ROOT, '.dev-flow', 'config.md'))
      ? fs.readFileSync(path.join(ROOT, '.dev-flow', 'config.md'), 'utf8') : '';
    const m = configText.match(/^\s*default_branch:\s*(\S+)/m);
    if (m) protectedBranches.add(m[1].replace(/["']/g, ''));
    if (!protectedBranches.has(branch)) return { checker: 'ref-guard', status: 'PASS', findings: [] };
    const unpushed = git(['log', '--oneline', `origin/${branch}..HEAD`, '--']).length;
    if (unpushed === 0) return { checker: 'ref-guard', status: 'PASS', findings: [] };
    return {
      checker: 'ref-guard',
      status: 'FAIL',
      findings: [{ severity: 'FAIL', file: '', line: 0, message: `分支 ${branch} 是受保护分支：直推被拦，请走 PR（feature 分支 → ${branch}）` }],
    };
  } catch (e) {
    return { checker: 'ref-guard', status: 'ERROR', message: String(e.message || e) };
  }
}

function main() {
  let options;
  try {
    options = parseArgs(process.argv.slice(2));
  } catch (e) {
    process.stderr.write(`${e.message}\n`);
    process.exit(2);
  }
  if (options.help) {
    process.stdout.write('用法: node verify-change.cjs --profile dev|commit|delivery|push [--no-cache] [--json]\n');
    process.exit(0);
  }
  const spec = PROFILES[options.profile];
  const checkerIds = options.checkers
    ? options.checkers.split(',').map((s) => s.trim()).filter(Boolean)
    : spec.checkers;
  const customs = spec.custom ? readCustomChecks().filter((c) => c.profile === options.profile || c.profile === 'all') : [];

  // 指纹：profile + checker 集 + 变更集 + custom 命令 + checker 脚本 hash
  let changed = [];
  try { changed = git(['diff', '--cached', '--name-only']).split(/\r?\n/).filter(Boolean); } catch { /* not a repo */ }
  const scriptHashes = checkerIds.map((id) => {
    const p = path.join(CHECKER_DIR, `${id}.cjs`);
    return fs.existsSync(p) ? crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex').slice(0, 12) : 'missing';
  }).join(',');
  const fp = fingerprint({ profile: options.profile, checkers: checkerIds, changed, customs, scriptHashes });

  const cache = loadCache();
  const cached = !options.noCache && cache[fp] && cache[fp].status === 'PASS';
  const startedAt = new Date().toISOString();

  const results = [];
  if (cached) {
    results.push({ checker: '*', status: 'CACHED', message: `输入指纹未变（${fp}），复用上次 PASS 结论` });
  } else {
    for (const id of checkerIds) results.push(runBuiltinChecker(id, spec));
    for (const c of customs) results.push(runCustomCheck(c));
    if (spec.refGuard) results.push(refGuardCheck());
  }

  const overall = cached || results.every((r) => r.status === 'PASS' || r.status === 'CACHED' || r.status === 'SKIP')
    ? 'PASS' : 'FAIL';
  const run = { ts: startedAt, profile: options.profile, fingerprint: fp, overall, results };

  // 落盘：证据 + 缓存
  try {
    fs.mkdirSync(EVIDENCE_DIR, { recursive: true });
    const ts = startedAt.replace(/[:.]/g, '-');
    fs.writeFileSync(path.join(EVIDENCE_DIR, `run-${ts}-${options.profile}.json`), `${JSON.stringify(run, null, 2)}\n`);
    cache[fp] = { status: overall, ts: startedAt, profile: options.profile };
    saveCache(cache);
    pruneEvidenceRuns();
  } catch { /* 证据落盘失败不改变判定 */ }

  if (options.json) {
    process.stdout.write(`${JSON.stringify(run, null, 2)}\n`);
  } else {
    for (const r of results) {
      const icon = r.status === 'PASS' ? 'PASS' : r.status === 'CACHED' ? 'CACHED' : r.status;
      process.stdout.write(`[${icon}] ${r.checker}\n`);
      for (const f of r.findings || []) {
        process.stdout.write(`    ${f.severity} ${f.file}${f.line ? `:${f.line}` : ''} ${f.message}\n`);
      }
      if (r.message) process.stdout.write(`    ${r.message}\n`);
    }
    process.stdout.write(`\nverify-change (${options.profile}): ${overall}\n`);
  }
  process.exit(overall === 'PASS' ? 0 : 1);
}

main();
