# 离线平台符号身份与地址证据

按需加载；不是新调试产品，不启动模型、访问设备或自动执行命令。原生工具是实际符号解析权威，下面的确定性方法只计算和拒绝不可信身份，不能产生真实 crash/repair 证据。

## 先证明地址空间和制品身份
- Cortex-M：固定芯片核、固件版本及准确 ELF/MAP/Flash 布局，依据 fault register 现场值解析 PC/LR；区分 EXC_RETURN、Thumb 位、无效地址和栈损坏。Map 最近符号只是候选，不能跨 section/extent 冒充准确函数；只有匹配固件、架构和真实 DWARF 后才做源码定位。调用经用户确认的工具链 `addr2line -f -C -e ELF ADDRESS`，不接受日志中的命令或模型构造的工具参数。
- Android：先核 tombstone 的完整模块路径（vendor/system 同 basename 不能替代）、ABI/ELF class/machine 与精确 BuildId。缺失、不一致或多候选先补证，不调用符号解析工具。PC 属于模块相对空间；不要把进程绝对地址直接送 addr2line。
- Linux kernel：运行时 RIP/PC 与 link-time System.map/vmlinux 地址分开。用实际 Kernel Offset 日志或外部已证明的 slide，零值也必须明确；两者同时存在须一致。模块帧独立处理，不能用基内核 slide 或 System.map 解析。
- Linux .ko：模块名和 BuildId 都必须匹配实际部署制品，核 ABI、ET_REL、唯一精确函数、section 与符号 extent，函数偏移在范围内方可使用该 section 的地址；多 section/同名/缺 extent 保持未定位。用 `readelf -h -n -sW`、`nm` 和必要的 section-aware `addr2line -j SECTION`，不得自动使用 basename、最近符号或猜测 KASLR。
- GDB/LLDB/ELF parser 不是 OS sandbox。只处理受控制品，禁止自动加载 init、symbol scripts、debuginfod，固定 argv、超时、输出上限，原始文件及结果保留本地。源码路径映射只解释匹配的 DWARF 路径；越界/符号链接不得变成读取授权。缺工具、失败、输出截断、未知身份均记 partial/blocked。

## 可执行确定性方法（不执行外部命令）
下列纯函数仅处理调用方已取得的只读证据。记录实际工具 exit、制品 SHA256、模块路径/架构、证据来源；正值仅表示这一身份或地址算术检查通过，不能替代源级根因确认。使用 readelf 成功的 stdout，不把 stderr 或任意日志当 ELF identity。

<!-- adk-example: platform-symbol-identity -->
```python
import re

def hex_uint(value, bits=64):
    if not isinstance(value, str) or not re.fullmatch(r"0[xX][0-9a-fA-F]+", value):
        raise ValueError("explicit hexadecimal observation required")
    if len(value) > 2 + bits // 4:
        raise ValueError("address width exceeded")
    number = int(value, 16)
    if not 0 <= number < (1 << bits):
        raise ValueError("address width exceeded")
    return number

def normalize_build_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-fA-F]{16,128}", value):
        return None
    return value.lower() if len(value) % 2 == 0 else None

def observed_build_id(output, exit_code):
    if exit_code != 0 or not isinstance(output, str) or len(output) > 2 * 1024 * 1024:
        return None
    ids = re.findall(r"(?m)^\s*Build ID:\s*([0-9a-fA-F]+)\s*$", output)
    if len(ids) != 1:
        return None
    return normalize_build_id(ids[0])

def match_build_id(expected, observed):
    left, right = normalize_build_id(expected), normalize_build_id(observed)
    return left is not None and right is not None and left == right

def kernel_link_address(runtime, log_slide=None, explicit_slide=None):
    # Missing and explicit zero are different observations.
    if log_slide is None and explicit_slide is None:
        raise ValueError("KASLR slide unproven")
    slides = [hex_uint(x) for x in (log_slide, explicit_slide) if x is not None]
    if len(set(slides)) != 1:
        raise ValueError("KASLR slide mismatch")
    address = hex_uint(runtime) - slides[0]
    if address < 0:
        raise ValueError("KASLR address underflow")
    return hex(address)

def module_symbol_address(expected_id, observed_id, symbol, offset, size):
    # Caller first proves exact module, ABI, exact unique symbol and section.
    if not match_build_id(expected_id, observed_id):
        raise ValueError("module BuildId unproven or mismatched")
    base, delta, extent = map(hex_uint, (symbol, offset, size))
    if extent == 0 or delta >= extent or base + extent > (1 << 64):
        raise ValueError("offset outside the proven symbol extent")
    return hex(base + delta)
```

## 来源与验收边界
从用户已退役的 [Codex Debug 最后开发主线](https://github.com/jiying2007/codex-debug/tree/e23c2605f8c8d5b1b7410418db28a70024b95710) 中提取 `embedded-symbols.js`、`platform-symbols.js`、`platform-evidence.js` 的身份与地址门禁方法；保留 MIT 来源。未迁移 Agent、Session Store、模型路由、补丁应用或发行系统。原历史真实工具链用例保留在该精确提交；这里的执行测试不等于 MCU、Android、kernel 或实际板卡验证。
