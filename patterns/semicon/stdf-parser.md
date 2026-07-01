---
id: semicon/stdf-parser
domain: semicon
classification: domain-data
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/stdf-parser
external_authority_required: true
---

# STDF/ATDF 测试数据解析 Pattern

> 启用条件：`config.patterns_enabled` 含 `semicon/stdf-parser`。
> 适用场景：解析半导体测试标准数据文件（STDF v4 二进制 / ATDF 文本），流式落库供良率/SPC 分析。

## 适用场景

- CP/FT 测试机产出 STDF v4 `.std` 二进制文件
- 离线 ATDF 文本格式批量导入
- 海量测试记录（单 wafer 数十万 die × 数十参数）流式入库

## Record 结构（STDF v4）

| Record | 名 | 用途 |
|--------|-----|------|
| FAR | File Audit | 文件头（版本/Endian） |
| MIR | Master Info | 批次主信息（Lot/设备/时间/操作员） |
| MRR | Master Results | 批次结果（结束时间/Disposition） |
| WIR | Wafer Info | 晶圆信息 |
| WRR | Wafer Results | 晶圆结果 |
| PIR | Part Info | 单 die 信息（X/Y 坐标） |
| PRR | Part Results | 单 die 结果（Pass/Fail/HBin/SBIN/测试数） |
| PTR | Parametric Test | 单参数测试值（含 LL/HL 上下限） |
| FTR | Functional Test | 功能测试位图 |
| HBR/SBR | Bin Summary | Hard/Soft Bin 汇总 |

## 编号步骤

1. **流式解析**（不全量加载到内存）：按 record 顺序读，FAR 定 Endian → MIR 建批次 → 逐 PIR/PRR/PTR 落库，避免 OOM
2. **二进制 Endian 处理**：FAR CPU_TYPE 字段决定大小端，必须按字节序读 NUM/UINT/I2 等，跨平台不能假设
3. **分片落库**：每 N 万条 die flush 一次（JDBC batch + `rewriteBatchedStatements`），单 wafer 一个事务避免大事务锁
4. **索引策略**：
   - `(lot_id, wafer_id, x, y)` 反查 die
   - `(lot_id, test_num)` 查参数分布
   - BRIN 索引 on `measured_at`（时序数据，BRIN 远小于 B-Tree）
5. **原始文件留档**：STDF 二进制存对象存储（minio/s3），DB 只存元数据 + 解析结果，满足审计可追溯
6. **幂等导入**：文件 SHA256 作为幂等键，重复导入同一文件直接跳过

## 伪代码（Java 流式）

```java
public void parseAndLoad(InputStream stdf, Long lotId) {
    String sha256 = sha256(stdf);
    if (importLog.existsBySha256(sha256)) return;  // 幂等
    objectStore.upload("stdf/"+lotId+"/"+sha256+".std", stdf);  // 留档

    try (StdfReader r = new StdfReader(stdf)) {  // 流式，不全加载
        MirRecord mir = r.readMir();  lotRepo.linkMir(lotId, mir);
        List<DieRecord> buf = new ArrayList<>(10000);
        Record rec;
        while ((rec = r.next()) != null) {
            switch (rec.type()) {
                case PRR: buf.add(toDie(rec)); break;
                case PTR: paramRepo.batchAdd(toParam(rec)); break;
            }
            if (buf.size() >= 10000) { dieRepo.batchInsert(buf); buf.clear(); }
        }
        if (!buf.isEmpty()) dieRepo.batchInsert(buf);
        importLog.markDone(lotId, sha256);
    }
}
```

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| OOM | 全文件读入内存 | 流式 record 迭代 |
| Endian 错读数值 | 假设小端 | 按 FAR.CPU_TYPE 切换 |
| 重复导入 | 无幂等键 | 文件 SHA256 去重 |
| 大事务锁表 | 单 wafer 单大事务 | 分片 batch + 小事务 |
| 原始文件丢失 | 只解析不留档 | 对象存储留 SHA256 命名副本 |

## 关联

- 解析结果供 `patterns/semicon/spc-control-chart.md` 计算
- 良率分析走列存（`config.storage.columnar: clickhouse`）
- 审计要求见 `patterns/semicon/data-integrity.md`
