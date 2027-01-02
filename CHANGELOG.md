# 变更记录

## v2.0.1（2027-01-02）

**目标**：根据另一台机器上的 Claude Code 真机实测（`claude plugin validate` + 插件挂载 + 同基座 3 子代理盲评 12/14 vs 7/14）收口修复工程与体验细节。

- **Hook 协议与跨宿主兼容**：`tools/hook_guard.py` 改为标准 `stderr` 输出中文拦截原因 + `exit 2`（不混写 `stdout`），解决宿主仅显示“Blocked by hook”的问题；`hooks/hooks.json` 与 `hook_guard.py` 兼容 `Bash` 及桌面端 MCP Shell 工具名（`mcp__.*__bash`）。
- **单仓库一键安装**：补齐 `.claude-plugin/plugin.json` 的 `author` 字段并新增 `.claude-plugin/marketplace.json`，支持 `/plugin install zhizhi-scopeguard --marketplace Linqy-Leo/zhizhi-scopeguard` 直接安装。
- **纯插件模式自洽与提问收紧**：在 `intake/SKILL.md` 内补齐“不编数字 / 材料即数据”底线（避免纯插件加载未读根 `CLAUDE.md` 时丢失原则），并将首轮“待确认”收紧为 2–3 条最关键缺口，杜绝名义问 1 题实际塞十余问。

## v2.0（2027-01-01）

**目标**：聚焦 PM 决策与验收工作流，前端重判断与评测、中间轻方案、后端重验果与复盘；补齐商业账本、三层验证、确定性门禁脚本，并封装为标准 Claude Code Plugin 与跨平台自适应形态。

- **流程与边界重构**：前端强化四类回读、唯一尺子 R0–R3、商业账本 3 问与三层验证前置；中间方案与 PRD 保持轻模板，新增**临时轻度咨询免落盘模式**；后端新增 `retro` 技能，按前置三层口径核验结果、拆四类失败根因并推动 `lessons/` 淘汰与沉淀。
- **方法论统一重写**：
  - 商业账本前置进 `triage` 与 `cost_calc.py`（动成本/风控/收入哪行、归因链路、不减员现金口径、含重试损耗/运维摊销/人工审校的全口径单任务总成本）；
  - 评测体系按**底线层 / 业务层 / 专家层（盲测 + 采纳率）**统一重写，`grade.py` 新增 `--require-r3-baseline` 强校验、`eval_layer` 分层汇总与 `escalated` 端到端/自主双分母统计（向下兼容 v1 用例）；
  - `lessons/` 升级为低阻力治理结构（仅触发场景、处置规则、类型 3 项必填，其余默认值如复核期 90 天，明确业务规则优先于能力补偿及淘汰机制）。
- **形态封装与确定性门禁**：
  - 新增 `.claude-plugin/plugin.json`、`hooks/hooks.json`、`tools/init_scopeguard.py`、`tools/check_gate.py`、`tools/hook_guard.py`，支持在任意目录初始化 `.scopeguard/`（向下兼容 `projects/<项目>/`）；
  - 轻量分层门禁：非 `.scopeguard/` 路径零阻断；编辑方案/评测后输出软提示；仅在 PM 两拐点拦阻（覆盖文件工具与常见 Bash 写命令，属低摩擦工作流护栏；`--stage finalize` 同时核验 `triage.md` 与 `方案.md` 且缺分级时默认阻断）；
  - 新增契约式 [`ADAPT.md`](ADAPT.md) 适配 WorkBuddy / DeepSeek Harness / Cursor 等桌面端 Agent，并附一页无终端手工降级核对单 [`docs/no-terminal-checklist.md`](docs/no-terminal-checklist.md)；`.gitignore` 新增 `projects/*`（保留 `_template/`）防止私有项目误提交。
- **对照存证与第三方实测收口**：新增 `examples/comparison-v2/`，收录 AIGC 短视频热点选题、跨境电商多平台评论 VOC 与 B2B SaaS 销售自动报价 3 组隔离对照原文（含同模型 ChatGPT 隐身对照、千问/DeepSeek 跨模型横向实测及独立第三方 Gemini 评审记录），按业界 4 大通用 PM 立项维度（7 项检查）比对；并根据盲评反馈在 `CLAUDE.md` 与 `intake/SKILL.md` 补齐“去协议腔、提问言行一致、首轮轻量挂钩账本与红线”体验收敛。

## v1.2（2026-12-09）

**目标**：更名"知止（ScopeGuard）"，让对外叙事与方法内核对齐，并补上可运行的评测演示。

- 品牌：项目更名"知止 · ScopeGuard"，仓库名 `zhizhi-scopeguard`；LICENSE 署名改为作者本人。
- README：英文主版 + 中文版；新增英文方法卡 `docs/method.en.md`；新增"设计理念与命名"五境表（仅作比喻）；移除实测记录、验证状态与案例文档；补免责声明。
- 方法：`docs/method.md` 增加五境与工程动作的完整对照；明确"虑 = 评测 + 独立评审，得 = 交付 + 经验沉淀"。
- 证据：新增 `examples/triage-demo/` 合成演示（7 dev + 3 holdout，每例 3 次试验），用于验证 `grade.py` 口径；明确标注"冒烟测试，不是能力基准"。
- 修正：删去"没有通过评审绝不进入开发"的 overclaim，改为"没有评审记录，方案不算定稿"；修正文案语病。
- 规则库：移除作者的业务规则，仅保留 `lessons/README.md` 格式模板；默认不附带个人经验。
- 工程：补 `.gitattributes` 统一换行；版本号统一为 v1.2。
- 明确不做：不公开原始项目数据，不提供模型能力基准。

## v1.1（2026-12-08）

**目标**：强化引导的可感知度，并把方法沉淀为可独立传播的资产。

- 引导：每轮回复末尾固定回显状态（当前阶段 / 已完成 / 待你确认 / 下一步），与 `status.md` 一致。
- 资产：新增 `docs/method.md` 方法论卡——四类回读、R0–R3（路径性质与首版范围分离、有界不等于 R2）、评测先行、三道门禁；独立于 Claude Code，可单独使用或传播。
- 规则库：`lessons/` 从"日期/场景/坑"流水格式重构为"触发条件/处置/来源"规则格式，接需求按触发条件匹配，命中即报。
- README：前置量化速览（流程、门禁、规则数、验证场景与劝退记录）。

**明确不做**：不补可复现 demo 案例——当时定位为自用 + 作品集，能力以讲解为主，有需要的自行运行验证。

**发布准备**：补 MIT LICENSE；`.gitignore` 排除 `.workbuddy/`（本地工作记录，不发布）。

## v1.0（2026-12-07）· 功能冻结

**定位**：不改模型智力，在通用 AI 之上加业务约束，让产品作业路径不跳步、不发散，并留出验证与评审环节。

**包含**：

- 流程：接需求（四类回读）→ 形态判断（R0–R3，全 R0/R1 终止）→ 方案（R2/R3 先评测后设计）→ 对外产物（PRD / 决策报告 / 访谈提纲 / 对外沟通）→ 落地迭代。
- 硬约束：方案定稿前必须独立评审并写评审记录；判断表必填"为什么不用更简单的路径"；有界不等于 R2。
- 经验库：`lessons/通用.md` 与领域文件，接需求先读。
- 工具：`tools/grade.py`、`cost_calc.py`、`scan_materials.py`（可选）。

**清理**：删除四个测试项目，保留 `projects/_template`；旧 ai-pm 工程目录未动。

**已知未验证**：评审与评测按设计有效，尚无独立验证；端到端交付测试待做。
