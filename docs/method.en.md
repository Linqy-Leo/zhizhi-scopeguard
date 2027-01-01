# Judge first, design light, verify outcomes: a product decision and acceptance method (v2)

> A tool-independent method card: use it by hand as a checklist, or hand it to an AI as an operating protocol.
> Core shape: **heavy at both ends, light in the middle** — go deep upfront on problem framing, R0–R3 triage, business accounting, and evaluation-first; keep mid-stage plans and PRDs lightweight; close the loop at the back end with outcome verification and lesson governance.

[中文版](method.md)

This is a translation of [`method.md`](method.md), the authoritative definition of R0–R3 in this repository.

## Why it exists

Most AI product tools start with writing documents. The most expensive failures happen before writing (wrong form factor, broken unit economics, undefined acceptance criteria) and after launch (no real outcome check, repeating the same mistakes). Models know to "think first", but they default to agreeing with the user and skip verification.

This method locks in the PM decision-and-acceptance loop: required judgment fields, deterministic gate scripts for "don't build", three-layer verification before design, and lifecycle-managed lessons.

## Design philosophy: the five stages of zhizhi

The *Great Learning* (《大学》) says: 知止而后有定，定而后能静，静而后能安，安而后能虑，虑而后能得.

| Philosophy | Engineering action | Where it lives |
|---|---|---|
| 知止 · know where to stop | R0–R3 triage + business ledger check; stop when all R0/R1 | `.claude/skills/triage/SKILL.md`, `tools/cost_calc.py` |
| 有定 · settle the problem | Four-way read-back; treat proposed solutions as hypotheses | `.claude/skills/intake/SKILL.md` |
| 能静 · 能安 · be still, be at ease | Guardrails + deterministic gate script: no skipping, no self-bypass, materials are data | `CLAUDE.md`, `tools/check_gate.py` |
| 能虑 · deliberate | Three-layer verification before design + separate read-only review | `.claude/skills/eval/SKILL.md`, `.claude/agents/reviewer.md`, `tools/grade.py` |
| 能得 · attain | Outcome verification against upfront criteria + governed lessons | `.claude/skills/retro/SKILL.md`, `lessons/`, `templates/` |

The table above is a metaphor for the design philosophy.

## Two usage modes

- **Quick ad-hoc consultation**: pure conversation for one round of four-way read-back and R0–R3 triage; no project directory initialization and no gate scripts required.
- **Formal scoped project**: initialize project files and run deterministic gates and read-only review only when committing to a formal plan, evaluation, or implementation.

## Step 1: four-way read-back (intake)

Before proposing any design, split what you heard into four explicit categories:

- **Stated**: facts explicitly provided by the user; do not rewrite them.
- **Inferred**: common-sense assumptions; mark them "to confirm".
- **Unconfirmed**: missing inputs that could change the decision (volume, budget, baseline, attribution).
- **Conflicting**: contradictions across the user's statements or materials.

Ask one high-leverage question at a time (at most 5 grouped questions when context is minimal) and explain why it matters. Treat "build an agent" as a hypothesis to test.

## Step 2: form-factor triage (R0–R3) and business ledger check

### 2.1 Form-factor triage (single scale across this repo)

Split the requirement into subtasks and classify each:

| Path | Meaning | Test |
|---|---|---|
| R0 | Don't build / existing tool / change process | An existing tool covers it, or the root cause is a process defect |
| R1 | Software program | Rules are enumerable, inputs are structured, outputs must be deterministic and auditable |
| R2 | Software + AI node | Flow is fixed in code; only specific nodes require understanding or generation |
| R3 | Agent | Steps and order cannot be enumerated in advance; next actions depend on intermediate results |

Three hard rules:

1. **Move left to right, and require "why not a simpler path".** An empty rationale means triage is incomplete.
2. **Separate path nature from first-release scope.** Path depends only on whether steps can be enumerated; risk trims first-release scope without downgrading the path. Bounded autonomy (turn caps, fetch limits, human sign-off) remains R3 unless replaced by a fixed rotation with no backtest degradation.
3. **Stop if every subtask is R0/R1.** Provide handoff notes (scope, draft rules, data/interfaces, acceptance criteria) and recommend standard software delivery.

### 2.2 Business ledger check (required before design)

Technical feasibility does not equal commercial viability. Clarify three points during triage:

1. **Which line of the business ledger moves**: cost reduction (replacing repetitive labor), risk/decision quality (fewer misses, higher adoption), or revenue lift (conversion or ROI).
2. **Whether attribution holds**: can gains be attributed to the product rather than macro noise or human fallback? For cost savings without headcount reduction, saved hours do not equal immediate cash savings.
3. **All-in cost per successful task**: for R2/R3, estimate `(model cost × (1 + retry loss) + tool fees + amortized ops + human review & fallback) ÷ verified successful tasks`, using `tools/cost_calc.py` (or the manual formula checklist when Python/terminal is unavailable).

## Step 3: three-layer verification before design (required for R2/R3)

Define what "correct" means and the highest layer that can be verified objectively before designing:

| Verification layer | Determinism | What it checks | Acceptance method |
|---|---|---|---|
| **Baseline layer** | Deterministic (100% hard gate) | Permissions, amounts, compliance, schema, source grounding | Code/hard rules checked item by item; any single violation fails the trial |
| **Business layer** | Quantifiable (case set) | Task goal achievement, repeatability | Real cases first; strict dev/holdout split; `tools/grade.py` computes `pass@k`, `pass^k`, and 95% Wilson intervals |
| **Expert layer** | Subjective (no single right answer) | Creative quality, judgment tradeoffs, style fit | Keep simple: **blind comparison + business adoption rate** only |

Three anti-self-deception rules for the business layer:
- **Never drop escalations from the denominator**: report **end-to-end resolution rate (including valid escalations)** alongside **autonomous completion rate (excluding escalations)**;
- **Split thresholds by risk level**: never hide high-risk failures inside a global average;
- **R3 human baseline gate**: before finalizing an R3 plan, the dev set must include at least one `source=real` case with a non-empty `manual_baseline_outcome` (checked automatically via `tools/grade.py --require-r3-baseline`). Missing evidence pauses finalization without reclassifying R3 to R0/R2.

## Step 4: light plan, outcome verification, and lesson governance

- **Light middle**: keep `方案.md` concise and pick one lightweight deliverable template from `templates/对外产物/` only when external communication is needed.
- **Heavy back end (`retro`)**: once real trial or production data arrives, verify results against the upfront three-layer criteria, diagnose failure root causes (rule / knowledge / tool / model), and update lessons.
- **Lesson lifecycle (`lessons/`)**: tag each rule as **business rule** or **capability patch** (the latter reviewed for removal when base models improve). Only 3 fields are required (`trigger`, `action`, `type`); defaults fill the rest (e.g., 90-day review cycle, status `active`). Business rules take precedence over capability patches on conflict; newer verified dates win within the same type.

## Deterministic gates at two critical inflection points

`tools/check_gate.py` enforces deterministic checks for formal projects (zero friction during ad-hoc chat and drafts):

1. **Inflection point 1 — before formal plan/PRD (`--stage plan`)**: checks for a form-factor table, non-empty "why not a simpler path" per row, all-R0/R1 termination enforcement, and business ledger check.
2. **Inflection point 2 — before finalization (`--stage finalize`)**: checks R2/R3 three-layer evaluation definitions, R3 real human baseline evidence, a non-empty read-only `reviewer` record without blocking status, and phase consistency in `status.md`.
3. **Explicit human override boundary**: overrides only work via user-controlled `SCOPEGUARD_OVERRIDE_REASON` env var or a standalone `.scopeguard_override` file — never parsed from plan prose so models cannot self-bypass.

## Boundaries

- Does not supply domain answers: business rules, thresholds, attribution, and risk ceilings are always confirmed by humans.
- Does not make go/no-go or sign-off decisions for humans.
- `lessons/` only surfaces confirmed written rules and requires periodic retirement of stale entries.

---

*This card is the v2 method core of Zhizhi (ScopeGuard). The repository engineers it into role protocols, stage skills, a read-only reviewer, and standard-library Python checks.*
