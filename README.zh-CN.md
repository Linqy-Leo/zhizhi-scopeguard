# 知止 · ScopeGuard

> **知止而后有定——先判断该不该做 AI / Agent、算清商业账本与三层验收口径，再写轻方案；跑完再按前置口径验结果、淘汰过期经验。**
>
> v2.0 · 方法内核：[`docs/method.md`](docs/method.md) · 跨平台挂载：[`ADAPT.md`](ADAPT.md) · English: [`README.md`](README.md)

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Claude Code Plugin](https://img.shields.io/badge/Claude_Code-Plugin_v2-blue)
![Cross-Platform](https://img.shields.io/badge/Agent-Cross--Platform-green)

## 它解决什么问题

AI 时代写代码和出 PRD 的速度越来越快，但最贵的失误依然发生在两头：
- **写之前**：把用户提的方案当需求、能用常规软件解决的事硬上 Agent、商业账本没算通、没定验收标准就开工；
- **上线之后**：只看好看的平均值、把转人工藏出分母、踩过的坑没有沉淀和淘汰机制。

知止不替代编程工具，也不做批量生成文档的机器。它把工作重心压在 PM 决策与验收两头（前端重判断与评测，中间轻方案，后端重验果与复盘）：
- **前端**：四类回读拆清事实与缺口 → **R0–R3** 形态分级（全 R0/R1 终止）→ **商业账本 3 问**（动成本/风控/收入哪行、归因链路、含人工审校与重试的全口径成本）→ **三层验证先于设计**（底线层 100% 硬规则 / 业务层双分母统计 / 专家层盲测与采纳率）；
- **中间**：方案与对外 PRD 保持轻模板；临时轻度咨询走纯对话，不建目录、不触发门禁；
- **后端**：收尾跑 `retro` 对照前置口径验真实结果、按四因拆解失败轨迹，并对 `lessons/` 执行低阻力治理（3 项必填 + 默认 90 天复核与过期淘汰）。

## 流程与两道确定性门禁

```mermaid
flowchart LR
  A["需求输入"] --> B{"轻度咨询 or 正式立项"}
  B -->|"轻度咨询"| C["纯对话：四类回读 + R0-R3 速判"]
  B -->|"正式立项 (.scopeguard/)"| D["intake 四类回读"]
  D --> E["triage R0-R3 + 商业账本"]
  E --> G1{"门禁 ① check_gate --stage plan"}
  G1 -->|"全 R0/R1"| F["终止 + 常规软件移交要点"]
  G1 -->|"含 R2/R3 通过"| G["eval 三层验证 → design 轻方案"]
  G --> H["review 只读评审"]
  H --> G2{"门禁 ② check_gate --stage finalize"}
  G2 -->|"通过 + 人拍板"| I["实现落地"]
  I --> J["retro 验果复盘 + lessons 淘汰沉淀"]
```

## 使用方式：内核平台无关，无终端也能用

| 使用环境 | 接入方式 | 门禁与脚本说明 |
|---|---|---|
| **Claude Code（主交付形态）** | 根目录内置 `.claude-plugin/plugin.json` 与 `hooks/hooks.json`，支持在任意项目通过 `tools/init_scopeguard.py` 初始化 `.scopeguard/` | 日常对话与非 `.scopeguard/` 草稿零阻断；编辑方案/评测后输出软提示；两拐点由 `hook_guard.py` + `check_gate.py` 做**机械结构预检**（覆盖文件工具与常见 Bash 写命令；属低摩擦工作流护栏，非操作系统级安全沙箱） |
| **WorkBuddy / DeepSeek Harness / Cursor 等桌面端 Agent** | 参考 [`ADAPT.md`](ADAPT.md)，复制第三节引导提示词交给目标 Agent 自动探测本地配置完成挂载 | 有终端时直接调用 `tools/*.py`；**无 Python 或无终端权限时，手工降级对照一页核对单 [`docs/no-terminal-checklist.md`](docs/no-terminal-checklist.md) 与各 SKILL 公式表** |
| **仅当检查单手用** | 直接阅读 [`docs/method.md`](docs/method.md) | 不依赖任何 AI 工具，可直接用于 PM 立项与评审 |

## 实证与演示

1. **裸模型 vs 知止 v2 隔离对照**（[`examples/comparison-v2/README.md`](examples/comparison-v2/README.md)）：
   覆盖 **3 个脱敏真实场景**，全部保留完整原始输出。为避免拿工具自定术语考自己，统一采用参考业界四大风险、问题准入与 AI Go/No-Go 标准的 **4 大通用 PM 立项维度 × 7 项检查** 比对：
   - 案例 1（AIGC 短视频热点选题 · 同基座子代理）：高基线裸模型 **1 达标 / 3 部分 / 3 未达标** vs 知止 v2 **7 达标**；
   - 案例 2（跨境电商多平台评论 VOC · 同基座子代理）：高基线裸模型 **1 达标 / 3 部分 / 3 未达标** vs 知止 v2 **6 达标 / 1 部分**（如实披露 1 处口头估数反例）；
   - 案例 3（B2B SaaS 销售自动报价 · 外部纯净网页 + **第三方独立模型 Gemini 评审**）：ChatGPT 裸模型 **4/14**、千问裸模型 **4/14** vs DeepSeek 读公开链接 **9/14**；**同模型 ChatGPT 隐身对照**中，读公开链接将约 4,000 字抢跑架构收束为约 750 字精准首轮澄清（零编造数字）。
   *(说明：3 案例定性行为对照，非大样本统计基准；各轮实验前提、裸模型快速脑暴优势与裁判指出的缺点均已如实披露于目录说明。)*

2. **评测脚本演示**（[`examples/triage-demo/README.md`](examples/triage-demo/README.md)）：

```bash
python tools/grade.py examples/triage-demo/cases.csv examples/triage-demo/outputs.csv --split dev
```

`grade.py` 同时支持 `--require-r3-baseline`（R3 真实人工基线硬校验）、`eval_layer` 三层分组与 `escalated` 双分母统计（端到端解决率与自主完成率并列，转人工不踢出分母）。

## 快速开始（按你的工具选一种，1 分钟上手）

### 方式 1：Claude Code（一行直接安装插件）

```bash
/plugin install zhizhi-scopeguard --marketplace Linqy-Leo/zhizhi-scopeguard
```

### 方式 2：WorkBuddy / DeepSeek Harness / Cursor 等桌面端 Agent

- 在仓库右侧 **Releases** 下载最新版 `Source code (zip)` 解压（或执行 `git clone https://github.com/Linqy-Leo/zhizhi-scopeguard.git`）；
- 打开 [`ADAPT.md`](ADAPT.md)，复制第三节引导提示词交给你的 Agent 自动挂载；无终端或无 Python 时，直接对照一页核对单 [`docs/no-terminal-checklist.md`](docs/no-terminal-checklist.md)。

### 方式 3：纯网页 AI 对话（ChatGPT / DeepSeek / Gemini 等，零安装）

直接在网页对话里粘贴以下链接，让模型先读再回答你的需求即可：

```text
https://raw.githubusercontent.com/Linqy-Leo/zhizhi-scopeguard/main/docs/method.md
```

---

### 正式立项本地脚本（可选，临时轻度咨询无需初始化）

```bash
# 1. 在任意目标目录初始化 .scopeguard/
python tools/init_scopeguard.py /path/to/your-project --name "项目名"

# 2. 拐点 ①：生成正式方案/PRD 前校验 R0–R3、全 R0/R1 终止与商业账本
python tools/check_gate.py /path/to/your-project --stage plan

# 3. 拐点 ②：定稿交付前校验三层评测、R3 人工基线与只读评审记录
python tools/check_gate.py /path/to/your-project --stage finalize
```

## 仓库目录

```
.claude-plugin/             Claude Code 插件清单（plugin.json + marketplace.json 一键安装）
hooks/hooks.json            轻量分层 Hook 配置（仅监听 .scopeguard/）
ADAPT.md                    跨平台契约式挂载指引
CLAUDE.md                   v2 主协议（轻度咨询分流 + 四步流程 + 沟通规则）
.claude/skills/             intake / triage / eval / design / review / retro（含手工公式降级表）
.claude/agents/             reviewer（只读评审角色）
docs/                       method.md（中文权威方法卡）/ method.en.md / no-terminal-checklist.md（无终端一页核对单）
lessons/                    README.md（3 项必填 + 默认 90 天复核与淘汰规则）
projects/_template/         立项轻模板（context.md / status.md / 方案.md）
templates/对外产物/          PRD、决策报告、访谈提纲、对外沟通轻模板
tools/                      init_scopeguard.py / check_gate.py / hook_guard.py / grade.py / cost_calc.py / scan_materials.py
examples/                   triage-demo/（打分脚本演示）+ comparison-v2/（3 组隔离对照原文与第三方独立评审记录）
```

## 边界与局限

- 不替人做决定：做不做、预算投不投、业务验收永远归人负责；
- 不替代联网核实：外部平台能力、定价、法规与行业数据须由人提供或核实；
- 门禁定位边界：`check_gate.py` 是面向自然语言 Markdown 的机械缺项预检（类似代码 linter），业务语义真实性仍由 `reviewer` 与人复核；Claude Code Hook 是低摩擦工作流护栏，并非操作系统级安全沙箱；无终端场景走 [`docs/no-terminal-checklist.md`](docs/no-terminal-checklist.md) 手工降级，约束力弱于脚本拦截；
- `examples/comparison-v2/` 为 3 个场景的行为对照存证，不代表跨模型大样本统计基准；
- `lessons/` 只保留经人确认写下的规则，需在 `retro` 收尾时按期复核淘汰。

## 免责声明与许可

本项目按“现状”提供，不构成专业建议；使用者在具体业务中自行判断并承担后果。采用 **MIT** 许可（见 [`LICENSE`](LICENSE)）；方法卡（`docs/method.md`）可自由引用，注明出处即可。
