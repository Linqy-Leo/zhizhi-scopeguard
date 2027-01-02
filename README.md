# 知止 · ScopeGuard

> **Know where to stop — decide whether to use AI/Agents at all, check the business ledger, and lock three-layer evaluation before writing a light plan; verify real outcomes and retire stale lessons afterward.**
>
> v2.0 · Method: [`docs/method.en.md`](docs/method.en.md) · Cross-Platform Guide: [`ADAPT.md`](ADAPT.md) · 中文版: [`README.zh-CN.md`](README.zh-CN.md)

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Claude Code Plugin](https://img.shields.io/badge/Claude_Code-Plugin_v2-blue)
![Cross-Platform](https://img.shields.io/badge/Agent-Cross--Platform-green)

## What problem it solves

Writing code and drafting PRDs have become fast, yet the costliest product mistakes still happen at both ends:
- **Before writing**: treating proposed solutions as requirements, forcing an agent onto software-solvable tasks, skipping unit economics, and building without acceptance criteria;
- **After shipping**: reporting flattering averages, dropping escalations from the denominator, and repeating the same mistakes with no lesson lifecycle.

ScopeGuard stays strictly focused on PM judgment and acceptance (heavy upfront judgment & evaluation, light mid-stage plans, heavy back-end outcome checks & retro):
- **Front end**: four-way read-back → single-scale **R0–R3** triage (stop if all R0/R1) → **3-question business ledger check** (which line moves, attribution, all-in cost including human review & retry loss) → **three-layer verification before design** (baseline hard rules / business dual-denominator metrics / concise expert blind comparison + adoption rate);
- **Middle**: lightweight plans and deliverable templates; ad-hoc quick consultations stay in pure chat with zero directory setup;
- **Back end**: `retro` checks real trial/production results against upfront criteria, classifies root causes (rule / knowledge / tool / model), and governs `lessons/` with low friction (3 required fields + 90-day default review & retirement).

## Workflow & Two Deterministic Gates

```mermaid
flowchart LR
  A["Requirement"] --> B{"Ad-hoc vs Formal"}
  B -->|"Ad-hoc chat"| C["Four-way read-back + quick R0-R3"]
  B -->|"Formal (.scopeguard/)"| D["intake read-back"]
  D --> E["triage R0-R3 + business ledger"]
  E --> G1{"Gate 1: check_gate --stage plan"}
  G1 -->|"All R0/R1"| F["Stop + standard software handoff"]
  G1 -->|"Has R2/R3"| G["eval 3-layer -> light design"]
  G --> H["read-only review"]
  H --> G2{"Gate 2: check_gate --stage finalize"}
  G2 -->|"Pass + human sign-off"| I["Build"]
  I --> J["retro outcome check + lessons retirement"]
```

## Packaging: Platform-Agnostic Core, Works Without Terminal

| Environment | Setup | Gates & Script Behavior |
|---|---|---|
| **Claude Code (primary package)** | Standard Plugin (`.claude-plugin/plugin.json` + `hooks/hooks.json`); initialize `.scopeguard/` in any directory via `tools/init_scopeguard.py` | Zero friction outside `.scopeguard/`; soft hints on `PostToolUse`; `PreToolUse` mechanical structural checks at the 2 PM inflection points (`hook_guard.py` + `check_gate.py`, covering file tools and common Bash writes — workflow guardrails, not an OS security sandbox) |
| **WorkBuddy / DeepSeek Harness / Cursor / Desktop Agents** | Follow [`ADAPT.md`](ADAPT.md): paste Section 3 into your Agent so it auto-discovers local config paths and mounts the workflow | Runs `tools/*.py` when terminal is available; **without Python/terminal, use manual fallback via the one-page checklist [`docs/no-terminal-checklist.md`](docs/no-terminal-checklist.md) and SKILL formula checklists** |
| **Manual checklist only** | Read [`docs/method.en.md`](docs/method.en.md) directly | Tool-independent checklist for PM scoping and acceptance |

## Evidence & Demos

1. **Isolated Bare Model vs ScopeGuard v2 Comparison** ([`examples/comparison-v2/README.md`](examples/comparison-v2/README.md)):
   Covers **3 desensitized PM scenarios** with full verbatim raw outputs archived. To avoid circular evaluation against ScopeGuard's own jargon, outputs are assessed on **4 industry-standard PM product discovery pillars (7 checks)** grounded in Marty Cagan's Four Risks, Product Discovery Intake, and AI Go/No-Go readiness:
   - Case 1 (AIGC short-video ideation · isolated subagents): high-baseline bare model **1 pass / 3 partial / 3 fail** vs ScopeGuard v2 **7 pass**;
   - Case 2 (cross-border e-commerce VOC · isolated subagents): high-baseline bare model **1 pass / 3 partial / 3 fail** vs ScopeGuard v2 **6 pass / 1 partial** (1 ungrounded verbal estimate transparently downgraded);
   - Case 3 (B2B SaaS sales agent · clean web sessions + **independent third-party Gemini review**): bare ChatGPT **4/14** and bare Qwen **4/14** vs DeepSeek reading the public repo links **9/14**; in a **same-model ChatGPT incognito control**, loading the public links compressed a ~4,000-char premature multi-agent blueprint into a ~750-char disciplined first-turn clarification with zero fabricated numbers.
   *(Note: 3-case qualitative behavioral comparison, not a large-N statistical benchmark; full experimental conditions, bare-model brainstorming strengths, and judge-identified defects are transparently documented in the comparison README.)*

2. **Scoring Script Smoke Demo** ([`examples/triage-demo/README.md`](examples/triage-demo/README.md)):

```bash
python tools/grade.py examples/triage-demo/cases.csv examples/triage-demo/outputs.csv --split dev
```

`grade.py` also supports `--require-r3-baseline` (hard check for a real human-run R3 baseline in `dev`), optional `eval_layer` grouping, and optional `escalated` dual-denominator reporting (end-to-end vs autonomous completion rates without dropping escalations from the denominator).

## Quick Start (Pick Your Environment)

### Option 1: Claude Code (One-Step Plugin Install)

```bash
/plugin install zhizhi-scopeguard --marketplace Linqy-Leo/zhizhi-scopeguard
```

### Option 2: WorkBuddy / DeepSeek Harness / Cursor / Desktop Agents

- Download the latest `Source code (zip)` from GitHub **Releases** (or run `git clone https://github.com/Linqy-Leo/zhizhi-scopeguard.git`);
- Open [`ADAPT.md`](ADAPT.md) and paste Section 3 into your Agent to auto-mount; without Python or terminal access, use the one-page manual checklist [`docs/no-terminal-checklist.md`](docs/no-terminal-checklist.md).

### Option 3: Plain Web Chat (ChatGPT / DeepSeek / Gemini — Zero Install)

Paste this method card URL directly into any web AI chat before sharing your requirement:

```text
https://raw.githubusercontent.com/Linqy-Leo/zhizhi-scopeguard/main/docs/method.en.md
```

---

### Local Scripts for Formal Scoped Projects (Skip for Ad-Hoc Chat)

```bash
# 1. Initialize .scopeguard/ in any project
python tools/init_scopeguard.py /path/to/your-project --name "my-project"

# 2. Gate 1: check R0–R3 rationale, all-R0/R1 stop rule, and business ledger before formal plan/PRD
python tools/check_gate.py /path/to/your-project --stage plan

# 3. Gate 2: check 3-layer eval, R3 human baseline, read-only review record, and status before finalization
python tools/check_gate.py /path/to/your-project --stage finalize
```

## Repository Layout

```
.claude-plugin/             Standard Claude Code plugin manifests (plugin.json + marketplace.json)
hooks/hooks.json            Lightweight layered hooks (scoped strictly to .scopeguard/)
ADAPT.md                    Contract-based cross-platform mounting guide
CLAUDE.md                   v2 operating protocol (ad-hoc vs formal split + 4-step loop)
.claude/skills/             intake / triage / eval / design / review / retro (with manual fallback checklists)
.claude/agents/             reviewer (separate read-only review role)
docs/                       method.md (authoritative Chinese card) / method.en.md / no-terminal-checklist.md
lessons/                    README.md (3 required fields + 90-day default review & retirement)
projects/_template/         Lightweight templates (context.md / status.md / 方案.md)
templates/对外产物/          Lightweight external deliverables (PRD, decision memo, interview guide, outreach)
tools/                      init_scopeguard.py / check_gate.py / hook_guard.py / grade.py / cost_calc.py / scan_materials.py
examples/                   triage-demo/ (scoring smoke test) + comparison-v2/ (3 isolated raw comparisons & third-party review)
```

## Limits

- Humans remain accountable for go/no-go, budgets, domain rules, and business sign-off.
- Does not replace live verification of platform features, pricing, or regulations.
- Gate scope limits: `check_gate.py` is a mechanical structural linter for natural-language Markdown (semantic quality still relies on `reviewer` and human judgment); Claude Code hooks are low-friction workflow guardrails rather than an OS security sandbox; non-terminal environments use manual fallback via [`docs/no-terminal-checklist.md`](docs/no-terminal-checklist.md), which is softer than script checks.
- `examples/comparison-v2/` is a transparent 3-case behavioral record, not a statistical benchmark across models.
- `lessons/` only preserves written rules and relies on periodic review/retirement during `retro`.

## Disclaimer & License

Provided "as is", without warranty of any kind. Licensed under **MIT** — see [`LICENSE`](LICENSE). The method card (`docs/method.en.md`) may be quoted freely with attribution.
