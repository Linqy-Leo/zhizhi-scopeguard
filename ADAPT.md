# 跨平台自适应挂载指引（`ADAPT.md`）

> 适用对象：**WorkBuddy、DeepSeek Harness（DSH）、Cursor、Windsurf、Codex、OpenCode** 或任何桌面端 / IDE Agent 工具。
> 设计原则：**本文件只声明源仓库资产清单与 3 条行为契约，不硬编码易过时的第三方配置文件路径**——把下面的引导提示词交给你的目标 Agent，由它自行探测当前环境的规则/技能目录完成挂载。

---

## 一、知止（ScopeGuard v2）平台无关内核清单

无论运行在哪个 Agent 平台上，知止的能力完全由以下纯文本与标准库脚本构成：

| 模块 | 仓库路径 | 职责 |
|---|---|---|
| 方法论内核 | `docs/method.md`（英文：`docs/method.en.md`） | R0–R3 唯一分级、商业账本、三层验证、收尾验果与经验治理 |
| 角色协议 | `CLAUDE.md` | 轻度咨询 vs 正式立项分流、沟通约束与五条原则 |
| 6 个阶段技能 | `.claude/skills/{intake,triage,eval,design,review,retro}/SKILL.md` | 从接需求到收尾复盘的完整 SOP（每个技能均内置无 Python 降级公式表） |
| 独立只读评审 | `.claude/agents/reviewer.md` | 不改文件，只核对原始文档与评测证据 |
| 经验库规范 | `lessons/README.md` | 3 项必填 + 默认复核期 90 天的低阻力经验治理 |
| 轻模板 | `projects/_template/`、`templates/对外产物/` | 方案、状态与对外沟通轻骨架 |
| 确定性脚本（可选） | `tools/{init_scopeguard,check_gate,grade,cost_calc,scan_materials}.py` | 纯 Python 标准库、零第三方依赖、不联网 |

---

## 二、目标平台挂载必须满足的 3 条行为契约

无论目标 Agent 用什么格式加载规则（如全局 Rules、Workspace Instructions、Skills 目录或自定义命令），挂载完成后应满足：

1. **模式分流契约**：
   - 临时轻度咨询：纯对话完成 1 轮四类回读 + R0–R3 速判，**不强制初始化 `.scopeguard/`**；
   - 正式立项落盘：在当前项目目录初始化 `.scopeguard/`（可运行 `python tools/init_scopeguard.py` 或按模板手建）再进入状态追踪。
2. **两拐点门禁契约**：
   - 拐点 ①（出正式方案/PRD 前）：必须先过 `check_gate.py --stage plan`（含逐行“为什么不是更左边”、全 R0/R1 终止与商业账本 3 问）；
   - 拐点 ②（标记定稿交付前）：必须先过 `reviewer` 只读审阅（不支持子代理时切换“清空视角”只读文件并明示独立性受限）及 `check_gate.py --stage finalize`；
   - 人工覆盖约定通过用户侧环境变量 `SCOPEGUARD_OVERRIDE_REASON` 或手动新建 `.scopeguard/.scopeguard_override` 触发，禁止 Agent 代填（属工作流护栏，非系统级安全沙箱）。
3. **无 Python / 无终端手工降级契约**：
   - 若目标桌面端工具没有终端权限或未安装 Python，跳过 `tools/*.py`，由用户与 Agent 手工对照 `docs/no-terminal-checklist.md` 及 `triage` / `eval` / `retro` 技能末尾的公式核对表核验并标注“手工核对”。

---

## 三、一键复制给你的目标 Agent（自动探测并挂载）

将本仓库克隆或下载到本地后，在你的 **WorkBuddy / DeepSeek Harness / Cursor** 等工具中粘贴下面这段提示词（把 `<知止仓库绝对路径>` 替换成实际路径）：

```markdown
请将我本地的「知止 ScopeGuard v2」PM 决策与验收工作流挂载到当前 Agent 环境。
知止仓库路径：<知止仓库绝对路径>

请你按以下 4 步自主完成探测与适配（不要猜测不存在的路径，改配置前先列出计划给我确认）：
1. 读取 `<知止仓库绝对路径>/ADAPT.md`、`docs/method.md` 与 `CLAUDE.md`，确认全部资产与 3 条行为契约；
2. 探测你当前运行环境支持的规则/指令/技能/子代理/Hook 加载机制与本地配置路径；
3. 按最小改动原则，把知止的协议、`skills/{intake,triage,eval,design,review,retro}` 与 `reviewer` 映射到当前环境：
   - 若支持子代理，映射 `reviewer` 为只读评审角色；不支持则在规则中注明“评审时清空视角仅读原文件”；
   - 若支持文件 Hook，参考 `hooks/hooks.json` 与 `tools/hook_guard.py` 只挂载 `.scopeguard/` 两拐点检查，确保日常讨论与草稿零阻断；不支持 Hook 则改为在触发 `design` / `review` 时手动调用 `tools/check_gate.py`；
   - 若当前环境无终端或无 Python 权限，启用各 SKILL 末尾的“手工公式核对表”降级条款，不额外改写代码；
4. 完成后，用 1 个虚拟小需求做一次“临时轻度咨询”演练（验证不强建目录、输出四类回读 + R0–R3 速判表），证明挂载生效。
```
