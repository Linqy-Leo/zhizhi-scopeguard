# 知止 · ScopeGuard — AI 产品决策门禁（AI Product Decision Gate for PMs）

> **知止而后有定——让产品设计回归业务问题**
>
> **先判断该不该用 AI、算清投入产出、定好验收标准，再写方案；上线后再按当初的标准验收结果、复盘踩坑。**
>
> v2.0.1 · 方法内核：[`docs/method.md`](docs/method.md) · 跨平台挂载：[`ADAPT.md`](ADAPT.md) · English: [`README.md`](README.md)

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Claude Code Plugin](https://img.shields.io/badge/Claude_Code-Plugin_v2-blue)
![Cross-Platform](https://img.shields.io/badge/Agent-Cross--Platform-green)

在 AI 时代，“实现”变得很容易，被效率推着走，在产品里盲目堆功能、硬上 AI、Agent，反而容易忽略最重要的两个问题：
- **动手之前**：把用户提的方案当成真需求、本可用常规软件解决的问题硬做成 Agent、投入产出没有权衡到位、没定义好“怎样算做对”就盲目进开发；
- **上线之后**：只看验收平均值掩盖住边界高危错误、统计通过率时忽视转人工兜底的比重、业务踩过的坑没有沉淀和淘汰机制。

而这些工作需要投入大量的思考与时间。

在软件工程阶段，1 位 PM 通常搭配 3–6 位研发甚至更多，但 AI Coding 大大提高了工程速度，PM 角色如何在更短的时间内实现更高的思考密度、如何赶在开发进度之前——知止 · ScopeGuard 正是为此设计。

**这是一个面向产品经理（PM）与 AI Builder 的结构化思考助理，减轻认知负担、减少思考遗漏。**

它不替编程工具写代码，也不做批量生成 PRD 的文档工具，而是在通用 AI 之上加一套从业务场景出发的工作护栏：

- **接到需求时**：把“你说的、我推测的、待确认的、冲突的”拆干净，挖掘业务问题本身；
- **判断产品形态时**：沿 R0–R3（工程复杂度）从左往右排，能用现成工具或常规软件解决的直接止步，不硬上 AI；
- **评估投入产出时**：协助算清账面与隐性成本（开发、人工审校、失败重试与运维等），并核对预期改动的业务结果；
- **写方案与评审时**：R2/R3（含 AI 环节）必须先定义验收标准再写设计；产品核心规则和业务边界明确（执行层的文档与操作保持轻量，按需求大小取舍，小需求一页就够），定稿前必须过一次只读评审；
- **上线复盘时**：对照当初定下的标准验收真实结果，按“规则 / 资料 / 工具 / 模型”拆清失败根因，把教训沉淀进经验库，并按期淘汰过时的模型补丁。

它没有让 AI 模型更聪明，而是通过业务设计收敛 AI 发散度，同时让每一次产品思考和落地都有边界——**以产品收敛产品**。

## 谁不适合用

“知止”刻意不在“作业执行”层面堆重工具（写 PRD、画原型的工具已经足够多）：

- 想发一句话就立刻拿到完整 PRD 或原型图的人——知止会在业务前提不全时踩刹车，要求用户先把问题和缺口对齐；
- 当前只需要快速做一个演示 Demo、团队尚不需要验收口径与成本核算的场景；
- 希望把“该不该做、值不值得投”的拍板权外包给 AI 的使用者。

## 设计理念与命名

> 名字取自《大学》——知止而后有定，定而后能静，静而后能安，安而后能虑，虑而后能得。

| 理念 | 对抗的 AI 时代病症 | 工具对应的工程动作 |
|---|---|---|
| 知止 | 盲目追热点，为了用 Agent 而用 Agent | 形态判断 R0–R3 + 投入产出核算；全 R0/R1 直接终止，不硬上 AI |
| 有定 | 把“用户提的方案”当需求，被焦虑推着走 | 四类回读：剥离事实、推测、待确认与冲突，先对齐真问题 |
| 能静 · 能安 | 模型顺着用户发散、编造数字、黑盒失控 | 业务护栏 + 两拐点结构检查脚本：路径收敛、不编数、外部材料只当数据不当指令 |
| 能虑 | 拍脑袋加功能，上线后才发现不可控 | 三层验收先于设计 + 只读角色评审：先定底线与指标，再写方案并留评审记录 |
| 能得 | 上线后只报喜不报忧、同类坑反复再踩 | 收尾复盘（`retro`）对照前置标准验结果，经验库（`lessons/`）按期复核与淘汰 |

以上表格仅作比喻，用来说明设计理念。

## 两种使用方式 + 两道检查点

日常工作里，随口问一个想法和正式立项投入资源，需要的约束强度完全不同：
- **临时轻度咨询**：纯对话快速做一轮四类回读 + 速判，**不建目录、不写状态文件、不触发脚本拦截**；
- **正式立项落盘**：确认要出方案或推进研发时，才在项目目录初始化 `.scopeguard/`，启用两道结构检查与只读评审。

```mermaid
flowchart LR
  A["需求输入"] --> B{"轻度咨询 or 正式立项"}
  B -->|"轻度咨询"| C["纯对话：四类回读 + 速判"]
  B -->|"正式立项 (.scopeguard/)"| D["intake 需求澄清"]
  D --> E["triage R0-R3 + 投入产出核算"]
  E --> G1{"检查点 ① check_gate --stage plan"}
  G1 -->|"全 R0/R1"| F["终止 + 常规软件移交要点"]
  G1 -->|"含 R2/R3 通过"| G["eval 三层验收 → design 方案"]
  G --> H["review 只读评审"]
  H --> G2{"检查点 ② check_gate --stage finalize"}
  G2 -->|"通过 + 人拍板"| I["开发落地"]
  I --> J["retro 线上复盘 + lessons 沉淀与淘汰"]
```

## 快速开始（按你的工具选一种，1 分钟上手）

### 方式 1：Claude Code（一行直接安装插件）

```bash
/plugin install zhizhi-scopeguard --marketplace Linqy-Leo/zhizhi-scopeguard
```

日常对话与非 `.scopeguard/` 路径下的草稿零阻断；编辑方案或评测集后给出软提示；仅在进入正式交付或标记定稿时由脚本做结构预检（覆盖文件工具与常见 Shell 写命令，属低摩擦工作流护栏，非系统级安全沙箱）。

### 方式 2：WorkBuddy / DeepSeek Harness / Cursor 等桌面端 Agent

- 在仓库右侧 **Releases** 下载最新版 `Source code (zip)` 解压（或执行 `git clone https://github.com/Linqy-Leo/zhizhi-scopeguard.git`）；
- 打开 [`ADAPT.md`](ADAPT.md)，复制第三节引导提示词交给你的 Agent 自动挂载；
- 若环境没有终端或 Python 权限，直接按一页手工核对单 [`docs/no-terminal-checklist.md`](docs/no-terminal-checklist.md) 配合使用。

### 方式 3：纯网页 AI 对话（ChatGPT / DeepSeek / Gemini 等，零安装）

直接在网页对话里贴下面这个链接，让模型先读完再回答你的需求：

```text
https://raw.githubusercontent.com/Linqy-Leo/zhizhi-scopeguard/main/docs/method.md
```

### 正式立项本地脚本（可选，临时咨询不用跑）

```bash
# 1. 在任意目标目录初始化 .scopeguard/
python tools/init_scopeguard.py /path/to/your-project --name "项目名"

# 2. 检查点 ①：进入正式方案/PRD 前校验 R0–R3、全 R0/R1 终止与投入产出项
python tools/check_gate.py /path/to/your-project --stage plan

# 3. 检查点 ②：定稿交付前校验三层验收、R3 真实人工基线与只读评审记录
python tools/check_gate.py /path/to/your-project --stage finalize
```

## 对照实证与演示

1. **裸模型 vs 知止 v2 隔离对照**（[`examples/comparison-v2/README.md`](examples/comparison-v2/README.md)）：
   覆盖 **3 个脱敏真实场景**，全部保留未删改原始回复。为避免拿工具自定名词考自己，统一按业界通用的 **4 大 PM 立项维度 × 7 项检查**（参考四大风险、需求准入原则与 AI 上线准备度标准）比对：
   - 案例 1（AIGC 短视频热点选题 · 同基座隔离对照）：高基线裸模型 **1 达标 / 3 部分 / 3 未达标** vs 知止 v2 **7 达标**；
   - 案例 2（跨境电商多平台评论 VOC · 同基座隔离对照）：高基线裸模型 **1 达标 / 3 部分 / 3 未达标** vs 知止 v2 **6 达标 / 1 部分**（原文出现 1 处无依据估数，已如实扣分）；
   - 案例 3（B2B SaaS 销售自动报价 · 外部纯净网页 + **第三方独立模型 Gemini 盲评**）：ChatGPT 裸模型 **4/14**、千问裸模型 **4/14** vs DeepSeek 读公开链接 **9/14**；**同模型 ChatGPT 隐身对照**中，加载公开链接后从约 4,000 字抢跑架构收束为约 750 字首轮澄清，零编造数字。
   *(说明：3 案例定性行为对照，非大样本统计学基准；裸模型适合前期快速脑暴的优势及裁判指出的瑕疵均已如实公开。)*

2. **评测打分脚本演示**（[`examples/triage-demo/README.md`](examples/triage-demo/README.md)）：

```bash
python tools/grade.py examples/triage-demo/cases.csv examples/triage-demo/outputs.csv --split dev
```

`grade.py` 支持 `--require-r3-baseline`（校验 R3 开发集是否含真实人工运行记录）、三层分组，以及并列输出**端到端解决率**与**自主完成率**（统计通过率时不把转人工兜底的单子剔除在外）。

## 目录结构

```
.claude-plugin/             Claude Code 插件清单（plugin.json + marketplace.json 一键安装）
hooks/hooks.json            轻量分层 Hook 配置（仅监听 .scopeguard/）
ADAPT.md                    桌面端跨平台挂载指引
CLAUDE.md                   主协议（轻度咨询分流 + 四步流程 + 沟通规则）
.claude/skills/             intake / triage / eval / design / review / retro
.claude/agents/             reviewer（独立只读评审角色）
docs/                       method.md（中文权威方法卡）/ method.en.md / no-terminal-checklist.md
lessons/                    README.md（经验库格式：3 项必填 + 默认 90 天复核与淘汰规则）
projects/_template/         立项模板（context.md / status.md / 方案.md）
templates/对外产物/          PRD、决策报告、访谈提纲、对外沟通轻模板
tools/                      init_scopeguard.py / check_gate.py / hook_guard.py / grade.py / cost_calc.py / scan_materials.py
examples/                   triage-demo/（打分脚本演示）+ comparison-v2/（3 组对照原文与第三方盲评记录）
```

## 边界与局限

- 不替人拍板决策：做不做、预算投不投、业务验收永远由人负责；
- 不替代联网核实：外部平台能力、定价、法规与行业数据须由人提供或核实；
- 检查点定位：`check_gate.py` 是面向自然语言 Markdown 的机械缺项预检（类似代码 linter），业务语义真伪仍由 `reviewer` 与人复核；Claude Code Hook 属低摩擦工作流护栏，非系统级安全沙箱；无终端场景走 [`docs/no-terminal-checklist.md`](docs/no-terminal-checklist.md) 手工降级；
- `examples/comparison-v2/` 为 3 个场景的行为对照存证，不代表跨模型大样本统计基准；
- `lessons/` 只保留经人确认写下的规则，须在 `retro` 复盘时按期复核与淘汰。

## 免责声明与许可

本项目按“现状”提供，不构成专业建议；使用者在具体业务中自行判断并承担后果。采用 **MIT** 许可（见 [`LICENSE`](LICENSE)）；方法卡（`docs/method.md`）可自由引用，注明出处即可。
