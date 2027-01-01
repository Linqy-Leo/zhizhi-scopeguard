# 本地确定性校验工具（v2）

全部脚本只依赖 Python 标准库，不联网，平台无关；默认作用于任意目录下的 `.scopeguard/`，向下兼容 `projects/<项目名>/`。

> 若本机 `python` 命令不可用，macOS/Linux 可换用 `python3`，Windows 可换用 `py`。

## 1. `init_scopeguard.py`（任意目录初始化正式立项目录）

仅在**正式立项落盘**时运行；临时轻度咨询无需初始化。

```bash
python tools/init_scopeguard.py [目标工作目录] --name "项目名"
```

## 2. `grade.py`（三层评测打分 + R3 人工基线校验）

读取 `evals/cases.csv` 与 `outputs.csv`，输出 `pass@k`、`pass^k`、95% Wilson 置信区间、底线层硬规则违规计数；存在 `eval_layer` 列时按三层验证分组；存在 `escalated` 列时并列报告**端到端通过率**与**自主完成率**（转人工不踢出分母）。

```bash
# 常规打分（兼容 v1 用例格式）
python tools/grade.py .scopeguard/evals/cases.csv <outputs.csv> --split dev

# R3 定稿前带真实人工基线硬校验（缺失返回退出码 3）
python tools/grade.py .scopeguard/evals/cases.csv <outputs.csv> --split dev --require-r3-baseline
```

## 3. `cost_calc.py`（商业账本与全口径成本估算）

计算含模型费、失败重试损耗（`retry_loss_rate`）、工具费、运维摊销（`ops_cost_per_day`）、人工审校（`human_review_minutes_per_task` × `human_hourly_cost` 或 `human_review_cost_per_task`）与转人工兜底的全口径单任务总成本。脚本不内置价格，需用户填入单价与来源日期。

```bash
python tools/cost_calc.py .scopeguard/cost-inputs.json
```

## 4. `check_gate.py`（PM 两拐点机械结构门禁预检）

面向自然语言 Markdown 的机械缺项预检（类似代码 linter），业务语义真实性仍由 `reviewer` 与人核对。在正式立项落盘场景下检查两个关键拐点（临时轻度咨询与草稿不触发）：
- `--stage plan`：校验形态判断表、逐行“为什么不是更左边的路径”、全 R0/R1 终止门禁与商业账本非空预检；
- `--stage finalize`：同时核验 `triage.md` 与 `方案.md`（未找到分级表默认阻断 fail-closed）、R2/R3 三层验证口径、R3 真实人工基线、只读评审结论与 `status.md`/`state.json` 阶段一致性；
- `--stage all`（默认）：两项同检，加 `--json` 可输出结构化 JSON 供 Hook 调用。

```bash
python tools/check_gate.py .scopeguard --stage plan
python tools/check_gate.py .scopeguard --stage finalize
```

**人工显式覆盖**：通过环境变量 `SCOPEGUARD_OVERRIDE_REASON="原因"` 或目标目录内独立文件 `.scopeguard_override` 生效，不解析方案正文文字。

## 5. `hook_guard.py`（Claude Code 轻量分层 Hook 护栏）

由 `hooks/hooks.json` 自动调用，通过 `stdin` 接收 Claude Code 的 `PreToolUse` / `PostToolUse` JSON 事件（低摩擦工作流护栏，非操作系统级安全沙箱）：
- 非 `.scopeguard/` 路径零阻断、零输出；
- 拦截 Agent 通过文件工具或常见 Bash 写命令代写 `.scopeguard/.scopeguard_override`；
- 编辑方案/评测集后在 `PostToolUse` 输出软检查提示（不阻断）；
- 仅在向 `.scopeguard/deliverables/` 写入正式交付物、将状态标为定稿/实现、或无视全 R0/R1 终止门禁强写 Agent 设计时在 `PreToolUse` 拦截（返回退出码 `2`）。

## 6. `scan_materials.py`（指令注入扫描）

扫描 `materials/`、`data/` 中的指令样文本，提醒业务负责人复核，防止材料内容越权当指令执行。

```bash
python tools/scan_materials.py .scopeguard
```

## 无 Python / 无终端环境的手工降级方式

当使用桌面端 Agent 无终端或无 Python 权限时，无需单独维护无脚本版本：直接对照一页核对单 [`docs/no-terminal-checklist.md`](../docs/no-terminal-checklist.md) 与各 SKILL（`triage` / `eval` / `retro`）末尾的手工公式表逐项核验并标注“手工核对”。
