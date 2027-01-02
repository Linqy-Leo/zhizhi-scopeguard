# 知止 · ScopeGuard — AI Product Decision Gate for PMs

> **Know where to stop — bring product design back to real business problems.**
>
> **Decide whether to use AI/Agents at all, check unit economics, and lock acceptance criteria before writing a plan; verify real outcomes and retire stale lessons after launch.**
>
> v2.0.1 · Method: [`docs/method.en.md`](docs/method.en.md) · Cross-Platform Guide: [`ADAPT.md`](ADAPT.md) · 中文版: [`README.zh-CN.md`](README.zh-CN.md)

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Claude Code Plugin](https://img.shields.io/badge/Claude_Code-Plugin_v2-blue)
![Cross-Platform](https://img.shields.io/badge/Agent-Cross--Platform-green)

Coding and drafting PRDs have become fast, yet the costliest product mistakes still happen at both ends:
- **Before building**: treating a proposed solution as a validated problem, forcing an agent onto software-solvable tasks, skipping ROI and unit economics, and entering development without clear acceptance criteria;
- **After shipping**: hiding high-risk failures behind global averages, dropping human-escalated cases out of pass-rate calculations, and repeating the same mistakes with no lesson retirement.

All of this takes deep thinking and real time.

In traditional software engineering, one PM could support 3–6 engineers or more. As AI coding accelerates implementation, the bottleneck shifts upstream: how can a PM achieve higher thinking density in less time and stay ahead of engineering velocity? **知止 · ScopeGuard** is built for that gap.

**A structured thinking assistant for Product Managers (PMs) and AI Builders to reduce cognitive load and catch blind spots early.**

It does not write code for coding agents or churn out bulk PRDs. Instead, it adds a business-grounded operating guardrail on top of general AI:
- **At intake**: separate stated facts, inferences, open gaps, and conflicts to uncover the real business problem;
- **At form-factor triage**: evaluate subtasks left-to-right on a single **R0–R3** complexity scale — stop immediately if existing tools or deterministic software suffice, rather than forcing AI;
- **At unit-economics & ROI check**: account for both visible and hidden costs (engineering, human review, retry loss, ops) and verify which business outcome actually moves;
- **At design & review**: for R2/R3 (AI-involved) parts, define three-layer acceptance criteria before design; keep core product rules and business boundaries explicit while keeping execution docs lightweight, and require a read-only review before finalizing;
- **At post-launch retro**: verify real results against upfront criteria, break down failures by root cause (rules / knowledge / tools / model), and govern `lessons/` with periodic retirement.

It does not make the underlying LLM smarter; it uses product discipline to bound AI divergence so every product decision has clear limits — **using product thinking to constrain product scope**.

## Who This Is Not For

ScopeGuard deliberately avoids heavy tooling at the execution layer (there are already plenty of PRD and prototyping generators):

- Anyone looking to drop one sentence and immediately get a full PRD or prototype — ScopeGuard puts on the brakes when key facts are missing and clarifies the problem first.
- Teams that only need a quick demo and do not yet require acceptance criteria or unit-economics checks.
- Users expecting AI to take over go/no-go or budget sign-off decisions.

## Two Usage Modes & Two Checkpoints

- **Quick ad-hoc consultation**: pure chat for one round of read-back and quick triage — **no `.scopeguard/` setup and no script blocks**.
- **Formal scoped project**: initialize `.scopeguard/` only when committing to a formal plan or implementation, activating two structural checkpoints and read-only review.

```mermaid
flowchart LR
  A["Requirement"] --> B{"Ad-hoc vs Formal"}
  B -->|"Ad-hoc chat"| C["Four-way read-back + quick triage"]
  B -->|"Formal (.scopeguard/)"| D["intake read-back"]
  D --> E["triage R0-R3 + ROI & unit economics"]
  E --> G1{"Gate 1: check_gate --stage plan"}
  G1 -->|"All R0/R1"| F["Stop + standard software handoff"]
  G1 -->|"Has R2/R3"| G["eval 3-layer -> plan"]
  G --> H["read-only review"]
  H --> G2{"Gate 2: check_gate --stage finalize"}
  G2 -->|"Pass + human sign-off"| I["Build"]
  I --> J["retro outcome check + lessons retirement"]
```

## Quick Start (Pick Your Environment)

### Option 1: Claude Code (One-Step Plugin Install)

```bash
/plugin install zhizhi-scopeguard --marketplace Linqy-Leo/zhizhi-scopeguard
```

Zero friction for normal chat and drafts outside `.scopeguard/`; soft hints on `PostToolUse`; structural `PreToolUse` checks at the two PM inflection points (covers file tools and common shell writes — workflow guardrails, not an OS security sandbox).

### Option 2: WorkBuddy / DeepSeek Harness / Cursor / Desktop Agents

- Download the latest `Source code (zip)` from GitHub **Releases** (or run `git clone https://github.com/Linqy-Leo/zhizhi-scopeguard.git`);
- Open [`ADAPT.md`](ADAPT.md) and paste Section 3 into your Agent to auto-mount;
- Without Python or terminal access, use the one-page manual checklist [`docs/no-terminal-checklist.md`](docs/no-terminal-checklist.md).

### Option 3: Plain Web Chat (ChatGPT / DeepSeek / Gemini — Zero Install)

Paste this method card URL directly into any web AI chat before sharing your requirement:

```text
https://raw.githubusercontent.com/Linqy-Leo/zhizhi-scopeguard/main/docs/method.en.md
```

### Local Scripts for Formal Scoped Projects (Skip for Ad-Hoc Chat)

```bash
# 1. Initialize .scopeguard/ in any project
python tools/init_scopeguard.py /path/to/your-project --name "my-project"

# 2. Gate 1: check R0–R3 rationale, all-R0/R1 stop rule, and ROI/unit-economics items before formal plan/PRD
python tools/check_gate.py /path/to/your-project --stage plan

# 3. Gate 2: check 3-layer eval, R3 human baseline, read-only review record, and status before finalization
python tools/check_gate.py /path/to/your-project --stage finalize
```

## Evidence & Demos

1. **Isolated Bare Model vs ScopeGuard v2 Comparison** ([`examples/comparison-v2/README.md`](examples/comparison-v2/README.md)):
   Covers **3 desensitized PM scenarios** with full verbatim raw outputs archived. To avoid circular evaluation against ScopeGuard's own jargon, outputs are assessed on **4 industry-standard PM product discovery pillars (7 checks)** grounded in Marty Cagan's Four Risks, Product Discovery Intake, and AI Go/No-Go readiness:
   - Case 1 (AIGC short-video ideation · isolated subagents): high-baseline bare model **1 pass / 3 partial / 3 fail** vs ScopeGuard v2 **7 pass**;
   - Case 2 (cross-border e-commerce VOC · isolated subagents): high-baseline bare model **1 pass / 3 partial / 3 fail** vs ScopeGuard v2 **6 pass / 1 partial** (1 ungrounded verbal estimate transparently downgraded);
   - Case 3 (B2B SaaS sales agent · clean web sessions + **independent third-party Gemini review**): bare ChatGPT **4/14** and bare Qwen **4/14** vs DeepSeek reading the public repo links **9/14**; in a **same-model ChatGPT incognito control**, loading the public links compressed a ~4,000-char premature multi-agent blueprint into a ~750-char disciplined first-turn clarification with zero fabricated numbers.
   *(Note: 3-case qualitative behavioral comparison, not a large-N statistical benchmark; full conditions, bare-model brainstorming strengths, and judge-identified defects are documented transparently.)*

2. **Scoring Script Demo** ([`examples/triage-demo/README.md`](examples/triage-demo/README.md)):

```bash
python tools/grade.py examples/triage-demo/cases.csv examples/triage-demo/outputs.csv --split dev
```

`grade.py` also supports `--require-r3-baseline` (hard check for a real human-run R3 baseline in `dev`), 3-layer grouping, and dual-denominator reporting (end-to-end vs autonomous completion rates without dropping human-escalated cases from the denominator).

## Repository Layout

```
.claude-plugin/             Standard Claude Code plugin manifests (plugin.json + marketplace.json)
hooks/hooks.json            Lightweight layered hooks (scoped strictly to .scopeguard/)
ADAPT.md                    Contract-based cross-platform mounting guide
CLAUDE.md                   Operating protocol (ad-hoc vs formal split + 4-step loop)
.claude/skills/             intake / triage / eval / design / review / retro
.claude/agents/             reviewer (separate read-only review role)
docs/                       method.md (authoritative Chinese card) / method.en.md / no-terminal-checklist.md
lessons/                    README.md (3 required fields + 90-day default review & retirement)
projects/_template/         Project templates (context.md / status.md / 方案.md)
templates/对外产物/          Lightweight external deliverables (PRD, decision memo, interview guide, outreach)
tools/                      init_scopeguard.py / check_gate.py / hook_guard.py / grade.py / cost_calc.py / scan_materials.py
examples/                   triage-demo/ (scoring smoke test) + comparison-v2/ (3 isolated raw comparisons & third-party review)
```

## Limits

- Humans remain accountable for go/no-go, budgets, domain rules, and business sign-off.
- Does not replace live verification of platform features, pricing, or regulations.
- Gate scope: `check_gate.py` is a mechanical structural linter for natural-language Markdown (semantic quality relies on `reviewer` and humans); Claude Code hooks are low-friction workflow guardrails rather than an OS security sandbox; non-terminal environments use manual fallback via [`docs/no-terminal-checklist.md`](docs/no-terminal-checklist.md).
- `examples/comparison-v2/` is a transparent 3-case behavioral record, not a statistical benchmark across models.
- `lessons/` only preserves written rules and relies on periodic review/retirement during `retro`.

## Disclaimer & License

Provided "as is", without warranty of any kind. Licensed under **MIT** — see [`LICENSE`](LICENSE). The method card (`docs/method.en.md`) may be quoted freely with attribution.
