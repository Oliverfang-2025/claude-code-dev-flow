#!/usr/bin/env node
/**
 * worktree-ownership：交付归属纪律
 * 来源：泛化自 OSAT-X 主仓 checker-43（worktree-delivery-ownership）。
 * 规则：受保护分支（config.project.default_branch + main/master）上
 * 不得有未提交的实施变更——实施必须走 feature 分支（dev-flow phase 05 worktree）。
 * 纯文档/配置变更（.md/.dev-flow/PLAN）豁免为 WARN。
 */
'use strict';

const path = require('node:path');
const { parseArgs, git, collectFiles, readConfigSection, yamlScalar, emit } = require('../lib/runtime.cjs');

const { options } = parseArgs(process.argv.slice(2));
const ROOT = process.cwd();

const DOC_ONLY_RE = /\.(md|markdown|txt)$|^\.dev-flow\//;
const BUILTIN_PROTECTED = new Set(['main', 'master']);

function main() {
  if (options.help) {
    process.stdout.write('用法: node worktree-ownership.cjs [--staged|--base <sha>|--files a,b]\n');
    process.exit(0);
  }
  const branch = git(['branch', '--show-current'], ROOT);
  const defaultBranch = yamlScalar(readConfigSection(ROOT, 'project'), 'default_branch') || 'main';
  const protectedBranches = new Set([...BUILTIN_PROTECTED, defaultBranch]);
  if (!protectedBranches.has(branch)) process.exit(0);

  const files = collectFiles(options);
  if (files.length === 0) process.exit(0);
  const codeFiles = files.filter((f) => !DOC_ONLY_RE.test(f));
  const findings = [];
  const hint = `当前在受保护分支 ${branch}：实施变更须走 feature 分支 + worktree（phase 05），文档变更除外`;
  if (codeFiles.length > 0) {
    findings.push({ severity: 'FAIL', file: codeFiles[0], line: 0, message: hint });
  } else {
    findings.push({ severity: 'WARN', file: files[0], line: 0, message: `受保护分支上的纯文档变更：确认属于治理/文档场景（${hint}）` });
  }
  process.exit(emit(findings, options, 'worktree-ownership'));
}

main();
