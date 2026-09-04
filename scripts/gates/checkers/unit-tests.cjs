#!/usr/bin/env node
/**
 * unit-tests：单测/集成测试执行门（执行型 checker）
 * 来源：泛化自 OSAT-X 主仓 verify-change S2「targeted-tests / backend-module-compile」检查模式。
 *
 * 从 config.build 读取三个可选命令并执行，非 0 退出码 = FAIL：
 *   unit_test        单元测试命令（如 mvn test / npm test / pytest）——未配置则 SKIP
 *   integration_test 集成测试命令（可选；未配置跳过该项）
 *   coverage_check   覆盖率断言命令（可选，如 mvn jacoco:check；未配置跳过该项）
 *
 * 语义：SKIP（全部未配置）不算失败；配置了但执行失败 = FAIL。
 * 超时：单命令默认 600s（测试套件慢），--timeout 可覆盖。
 */
'use strict';

const { execFileSync } = require('node:child_process');
const path = require('node:path');
const fs = require('node:fs');
const { parseArgs, readConfigSection, yamlScalar, emit } = require('../lib/runtime.cjs');

const { options, extra } = parseArgs(process.argv.slice(2), {
  '--timeout': { key: 'timeout', type: 'int' },
});
const ROOT = process.cwd();
const TIMEOUT_MS = (Number(extra.timeout) > 0 ? Number(extra.timeout) : 600) * 1000;
const TAIL_LINES = 15;

function runCommand(label, command, findings) {
  try {
    const out = execFileSync(command, {
      cwd: ROOT, shell: true, encoding: 'utf8',
      timeout: TIMEOUT_MS, maxBuffer: 32 * 1024 * 1024,
      env: { ...process.env, CI: '1' },
      stdio: ['ignore', 'pipe', 'pipe'],
    });
    findings.push({ severity: 'INFO', file: '', line: 0, message: `${label} 通过（${command}）` });
    return true;
  } catch (e) {
    // exit 5 = "没有收集到测试"的跨工具约定码（python unittest/pytest 同为 5）：
    // 区分"测试挂了"（FAIL）与"没有测试"（WARN——冷启动/纯非代码变更场景）
    if (e.status === 5) {
      findings.push({
        severity: 'WARN',
        file: '',
        line: 0,
        message: `${label} 未收集到任何测试（exit=5，unittest/pytest 的"零测试"约定码）：本次交付若含代码变更须先补测试再重跑`,
      });
      return true;
    }
    const tail = String(e.stdout || e.stderr || e.message || '').split(/\r?\n/).filter(Boolean).slice(-TAIL_LINES);
    findings.push({
      severity: 'FAIL',
      file: '',
      line: 0,
      message: `${label} 失败（${command}，exit=${e.status ?? '?'}${e.killed ? '，超时' : ''}）：\n    ${tail.join('\n    ')}`,
    });
    return false;
  }
}

function main() {
  if (options.help) {
    process.stdout.write('用法: node unit-tests.cjs [--timeout 秒]（命令取自 config.build.unit_test/integration_test/coverage_check）\n');
    process.exit(0);
  }
  const buildSection = readConfigSection(ROOT, 'build');
  const unitTest = yamlScalar(buildSection, 'unit_test');
  const integrationTest = yamlScalar(buildSection, 'integration_test');
  const coverageCheck = yamlScalar(buildSection, 'coverage_check');

  if (!unitTest) {
    process.stdout.write(`${JSON.stringify([{ checker: 'unit-tests', severity: 'INFO', file: '', line: 0, message: 'config.build.unit_test 未配置：SKIP（在 .dev-flow/config.md 配置后 delivery/push profile 将执行单测门）' }])}\n`);
    process.exit(2); // SKIP 语义：未配置 ≠ 通过
  }

  const findings = [];
  runCommand('单测', unitTest, findings);
  if (integrationTest) runCommand('集成测试', integrationTest, findings);
  if (coverageCheck) runCommand('覆盖率断言', coverageCheck, findings);
  process.exit(emit(findings, options, 'unit-tests'));
}

main();
