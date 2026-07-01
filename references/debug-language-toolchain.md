# 调试工具链（Debug Language Toolchain）

> dev-flow v2.3.0 调试技能的语言工具速查。
> 方法论见 `references/debug-best-practices.md`；核心四阶段流程见 `phases/_common.md §error-handling-pattern`。
> 按 `{{config.stack.language}}` 选用对应章节。工具只产出证据，根因靠分析。

## 通用工具（所有语言）

| 工具 | 用途 | 用法 |
|------|------|------|
| git bisect | 回归二分定位引入坏行为的 commit | 见 `debug-best-practices.md` 技法 3 |
| 增强日志 | 在组件边界收集证据（四阶段 Phase 1）| 打印"进入 / 离开 / 输入 / 输出 / 状态" |
| 二分注释法 | 不知哪段坏 | 注释掉一半代码，看 bug 是否消失，逐层收敛 |
| 最小复现 | 隔离 bug | 删到最小仍能复现的 case，去掉无关项 |
| strace / ltrace | 系统调用 / 库调用追踪（Linux）| `strace -f -e trace=openat,read <cmd>` |

## Java

| 工具 | 场景 | 命令 / 用法 |
|------|------|------------|
| jstack | 线程死锁 / 卡住 | `jstack <pid>` 抓全部线程栈 |
| jmap | 内存泄漏 / OOM | `jmap -dump:live,format=b,file=heap.hprof <pid>` → MAT 分析 |
| jdb | 命令行断点调试 | `jdb -sourcepath src Main` / `jdb -attach <pid>` |
| Arthas | 生产热诊断（方法入参/返回/耗时，不重启）| `thread` / `watch 类 方法 '{params,returnObj}'` / `trace` / `jad` |
| VisualVM / JConsole | GUI 监控堆 / 线程 / GC | 连接本地 pid 或 jstatd |
| 远程调试 | IDE 连远程 JVM | `-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005` |

**常见场景**：OOM → jmap dump + MAT 看 retained size；死锁 → jstack 找 "Found one Java-level deadlock"；慢 → Arthas trace 看方法耗时链。

## Python

| 工具 | 场景 | 命令 |
|------|------|------|
| pdb | 命令行断点调试 | `python -m pdb script.py`；代码内 `breakpoint()`（3.7+）|
| ipdb | pdb 增强版（语法高亮 / 补全）| `pip install ipdb`，仍用 `breakpoint()` 触发 |
| faulthandler | 崩溃无 Python 堆栈（C 扩展 / 段错误）| `python -X faulthandler script.py` 或 `import faulthandler; fault.enable()` |
| traceback | 主动打印调用栈 | `import traceback; traceback.print_stack()` |
| -X dev | 开发模式（更严格校验 / 警告）| `python -X dev script.py` |
| logging | 分级结构化日志 | `logging.basicConfig(level=logging.DEBUG)` |

**常见场景**：隐蔽崩溃 → faulthandler 抓 C 层堆栈；数据流坏值 → 函数边界 logging 输入输出；死循环 → pdb 中 `Ctrl+C` 进调试器看当前位置。

## JavaScript / TypeScript

| 工具 | 场景 | 命令 |
|------|------|------|
| Chrome DevTools | 浏览器端断点 / 网络 / 性能 | F12 → Sources（断点）/ Performance / Network / Memory |
| node --inspect | Node.js 断点（连 Chrome / VS Code）| `node --inspect script.js` → 打开 `chrome://inspect` |
| VS Code debugger | IDE 断点（推荐 Node/TS 日常）| 配 launch.json，F5 启动 |
| console.* | 快速日志 | `console.log` / `error` / `table`（结构化）/ `trace`（栈）|
| source map | 编译后代码定位回源码 | 确保 `devtool: 'source-map'`，断点对到 `.ts` 而非编译产物 |

**常见场景**：异步乱序 → DevTools 开 "Async Stack Traces"；内存泄漏 → Memory → Heap snapshot 前后对比；接口异常 → Network 看 request/response。

## Go

| 工具 | 场景 | 命令 |
|------|------|------|
| dlv (delve) | Go 标准断点调试器 | `dlv debug` / `dlv attach <pid>` / `dlv test` |
| pprof | CPU / 内存 / goroutine profile | `import _ "net/http/pprof"`；`go tool pprof http://host/debug/pprof/profile?seconds=30` |
| -race | 数据竞争检测（并发 bug 神器）| `go run -race` / `go test -race` / `go build -race` |
| GODEBUG | 运行时调试开关 | `GODEBUG=gctrace=1`（GC 日志）/ `schedtrace=1000`（调度器）|
| fmt.Println | 快速打印（Go 文化：少依赖日志库）| 临时打印 + `defer fmt.Println("done")` |

**常见场景**：并发 bug → `-race` 抓 data race；goroutine 泄漏 → pprof `goroutine` 看阻塞栈；性能 → pprof `profile` 定位热点函数。

## Rust

| 工具 | 场景 | 命令 |
|------|------|------|
| RUST_BACKTRACE | panic 打印完整栈 | `RUST_BACKTRACE=1 cargo run`（`=full` 显示源码级）|
| eprintln! | 快速日志到 stderr（不污染 stdout）| `eprintln!("debug: {:?}", x)` |
| RUST_LOG | env_logger 分级日志 | `RUST_LOG=debug cargo run`（配合 `log` + `env_logger` crate）|
| rust-gdb / rust-lldb | 命令行断点（debug profile 自带符号）| `rust-gdb target/debug/二进制名` |
| cargo test | 测试驱动定位 | `cargo test -- --nocapture`（看 println）/ `--test <name>` 跑单测 |

**常见场景**：panic 定位 → `RUST_BACKTRACE=1` 看栈；unsafe / 内存 → rust-gdb 看 raw 状态；性能 → `cargo flamegraph`（基于 perf）生成火焰图。

## 选用原则

1. **先明确语言**：读 `{{config.stack.language}}` 选章节
2. **先复现**：用通用工具（最小复现 / 增强日志）拿到稳定 case
3. **按症状选工具**：
   - 崩溃 / 无堆栈 → faulthandler(Python) / RUST_BACKTRACE(Rust) / jstack(Java)
   - 卡住 / 死锁 → jstack(Java) / dlv(Go) / DevTools
   - 慢 → pprof(Go) / Arthas trace(Java) / DevTools Performance
   - 逻辑错 → 断点调试（pdb / jdb / dlv / rust-gdb / DevTools）
   - 并发 → -race(Go) / Arthas(Java)
4. **工具只产出证据**，根因仍靠四阶段分析（`_common.md §error-handling-pattern`）
