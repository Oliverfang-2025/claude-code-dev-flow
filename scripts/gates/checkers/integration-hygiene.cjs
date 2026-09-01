#!/usr/bin/env node
/**
 * integration-hygiene：默认测试套件外部集成卫生
 * 来源：泛化自 OSAT-X 主仓 checker-40（external-integration-test-hygiene）。
 * 原则：默认测试套件（无标签/单跑）不得触达真实外部服务（生产 URL、
 * 远端 MQ/Redis/DB 主机）。本地（localhost/127.0.0.1/.internal 测试段）豁免；
 * 显式真实集成测试需带标记目录或文件名标识（integration/live/real）。
 */
'use strict';

const { parseArgs, collectFiles, readFileSafe, emit } = require('../lib/runtime.cjs');

const { options } = parseArgs(process.argv.slice(2));

const TEST_FILE_RE = /(?:[._](?:test|spec|e2e)\.[cm]?[jt]sx?)$/i;
const LIVE_TAG_RE = /(?:^|[/\\])(?:integration|live|real)[/\\]|[-.](?:integration|live|real)[._]/i;

// 疑似真实外部端点的信号（远端主机名、非本地的 MQ/Redis/DB 连接）
const EXTERNAL_RE = [
  /\b(?:amqp|mqtt):\/\/(?!localhost|127\.0\.0\.1)/i,
  /\bredis(?:s)?:\/\/(?!localhost|127\.0\.0\.1)/i,
  /\b(?:jdbc|mongodb(?:\+srv)?):\/\/(?!localhost|127\.0\.0\.1)/i,
  /\bhttps?:\/\/(?!localhost|127\.0\.0\.1|0\.0\.0\.0|\$\{|\{\{)[a-z0-9-]+(?:\.[a-z0-9-]+)+\.(?:com|cn|net|io|org|internal)(?::\d+)?(?:\/|\b)/i,
  /\b(?:PROD|STAGING)[_A-Z]*(?:URL|HOST|ENDPOINT)\s*[:=]/,
];

function main() {
  if (options.help) {
    process.stdout.write('用法: node integration-hygiene.cjs [--staged|--base <sha>|--files a,b]\n');
    process.exit(0);
  }
  const findings = [];
  for (const file of collectFiles(options)) {
    if (!TEST_FILE_RE.test(file)) continue;
    const isLiveTagged = LIVE_TAG_RE.test(file);
    const text = readFileSafe(process.cwd(), file);
    if (!text) continue;
    const lines = text.split(/\r?\n/);
    for (let i = 0; i < lines.length; i += 1) {
      for (const re of EXTERNAL_RE) {
        if (re.test(lines[i])) {
          findings.push({
            severity: isLiveTagged ? 'INFO' : 'FAIL',
            file,
            line: i + 1,
            message: isLiveTagged
              ? '真实集成测试（已带 live/integration 标识）：确认有独立 profile/标签，不进默认套件'
              : '默认测试套件疑似触达真实外部端点：改 mock/容器 fixture，或移入 live/integration 标识目录并配独立 profile',
          });
          break;
        }
      }
    }
  }
  process.exit(emit(findings, options, 'integration-hygiene'));
}

main();
