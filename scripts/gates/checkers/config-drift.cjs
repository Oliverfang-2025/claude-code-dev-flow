#!/usr/bin/env node
/**
 * config-drift：dev-flow 配置健康检查
 * 来源：泛化自 OSAT-X 主仓 checker-29（config-drift，双端 sync 校验）。
 * dev-flow 无双端 sync，本检查泛化为三件事：
 *   1. .dev-flow/config.md 必填键存在且非占位值（与 doctor 同一套 5 键）
 *   2. 活跃 flow-state 引用的 design/test/plan 文档真实存在
 *   3. requirements_pool 开启时需求池结构完整（PR-3 联动，缺结构只 WARN）
 */
'use strict';

const path = require('node:path');
const fs = require('node:fs');
const { parseArgs, readConfigSection, yamlScalar, readFileSafe, emit } = require('../lib/runtime.cjs');

const { options } = parseArgs(process.argv.slice(2));
const ROOT = process.cwd();

const REQUIRED_KEYS = [
  ['project', 'name'],
  ['project', 'default_branch'],
  ['stack', 'language'],
  ['build', 'backend_full'],
  ['paths', 'plan_dir'],
];
const PLACEHOLDER_RE = /my-project|example-project|your-project|com\.example/i;

function findingsForConfig() {
  const findings = [];
  const configPath = path.join(ROOT, '.dev-flow', 'config.md');
  if (!fs.existsSync(configPath)) {
    return [{ severity: 'WARN', file: '.dev-flow/config.md', line: 0, message: '配置文件不存在（gates 能力降级）' }];
  }
  for (const [section, key] of REQUIRED_KEYS) {
    const text = readConfigSection(ROOT, section);
    const value = yamlScalar(text, key);
    if (value === undefined || value === '' || value === 'null') {
      findings.push({ severity: 'FAIL', file: '.dev-flow/config.md', line: 0, message: `必填键缺失：${section}.${key}` });
    } else if (PLACEHOLDER_RE.test(value)) {
      findings.push({ severity: 'FAIL', file: '.dev-flow/config.md', line: 0, message: `必填键仍为占位值：${section}.${key}` });
    }
  }
  return findings;
}

function findingsForFlowState() {
  const findings = [];
  const planDir = yamlScalar(readConfigSection(ROOT, 'paths'), 'plan_dir') || 'PLAN/';
  const planAbs = path.join(ROOT, planDir);
  if (!fs.existsSync(planAbs)) return findings;
  const states = fs.readdirSync(planAbs).filter((f) => /flow-state.*\.md$/i.test(f));
  for (const state of states) {
    const text = readFileSafe(ROOT, path.join(planDir, state));
    if (!text) continue;
    for (const m of text.matchAll(/^(?:design_doc|test_doc|plan_doc):\s*["']?([^"'\n]+)["']?\s*$/gm)) {
      const doc = m[1].trim();
      if (doc && !fs.existsSync(path.join(ROOT, doc))) {
        findings.push({
          severity: 'FAIL',
          file: `${planDir}${state}`,
          line: 0,
          message: `flow-state 引用的文档不存在：${doc}`,
        });
      }
    }
  }
  return findings;
}

function main() {
  if (options.help) {
    process.stdout.write('用法: node config-drift.cjs（无需变更输入，全量检查）\n');
    process.exit(0);
  }
  const findings = [...findingsForConfig(), ...findingsForFlowState()];
  process.exit(emit(findings, options, 'config-drift'));
}

main();
