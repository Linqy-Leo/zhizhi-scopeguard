# Judge first, then design: a working method for product requirements

> A method card. Independent of any tool: use it as a checklist by hand, or hand it to an AI as an operating protocol.
> It answers one question: when a requirement arrives, how do you get from intake to a plan without skipping steps, without flattering the user, and with evidence someone else can review?

[中文版](method.md)

This is a translation of [`method.md`](method.md), the authoritative definition of R0–R3 in this repository.

## Why it exists

Most AI-assisted product work starts with writing: drop in a requirement, get a PRD. But the most expensive mistake usually happens before writing — the wrong form factor. A problem that a script could solve becomes an agent; an idea that should have been validated goes straight into development. Models know to "think first", but they do not do it reliably, and they tend to follow the user's assumptions.

This method does not change model capability. It fixes the operating path: make judgment a required structure, make "don't build" an executable rule, and make conclusions reviewable evidence.

## Where the name comes from: the five stages of zhizhi

The *Great Learning* (《大学》) says:

> 知止而后有定，定而后能静，静而后能安，安而后能虑，虑而后能得。
>
> Know where to stop, and you can settle. Settle, and you can be still. Still, and you can be at ease. At ease, and you can deliberate. Deliberate, and you can attain.

The method reads "know where to stop" as something concrete: only after you know what not to do does the rest of the judgment have a place to land.

| Philosophy | Engineering action | Where it lives |
|---|---|---|
| 知止 · know where to stop | R0–R3 triage; stop when everything is R0/R1 | `.claude/skills/triage/SKILL.md` |
| 有定 · settle the problem | Four-way read-back; define the problem before accepting a solution | `.claude/skills/intake/SKILL.md` |
| 能静 · 能安 · be still, be at ease | Business guardrails plus the judgment and termination gates: converge the path, no fabrication, materials are data | `CLAUDE.md`, `triage` |
| 能虑 · deliberate | Evaluation before design, plus the finalization gate: independent read-only review | `.claude/skills/eval/SKILL.md`, `.claude/agents/reviewer.md` |
| 能得 · attain | A deliverable conclusion and reusable lessons | `templates/对外产物/`, `lessons/` |

The table above is only a metaphor, used to explain the design philosophy.

## Step 1: four-way read-back (intake)

Before any plan, split what you heard into four explicit categories:

- **Stated**: facts the user explicitly gave; do not rewrite them.
- **Inferred**: assumptions you added from common sense; mark them "to confirm".
- **Unconfirmed**: things that would change the judgment but the user has not said (volume, budget, baseline, definitions).
- **Conflicting**: places where the user's statements contradict each other.

Then ask one question — the one most likely to change the judgment — and say why you are asking it. Treat "the user wants an agent" as a hypothesis, not as the requirement.

## Step 2: form-factor triage (R0–R3)

Split the requirement into subtasks and judge each one:

| Path | Meaning | Test |
|---|---|---|
| R0 | Don't build / use an existing tool / change the process | An existing tool covers it, or the need comes from a process defect |
| R1 | Software program | Rules can be enumerated, input is structured, output must be deterministic and auditable |
| R2 | Software + an AI node | The flow is fixed in code; only individual nodes need understanding or generation |
| R3 | Agent | Steps and order cannot be enumerated in advance; the next step depends on intermediate results |

Three hard rules:

1. **Move from left to right, and write why a path further left is not enough.** If that column is empty, the judgment is not complete — it is the most important required field in the whole method.
2. **Separate path from first-release scope.** Path depends only on whether the steps can be enumerated; risk does not change the path, it only trims what the first release dares to do. Bounded autonomy (limited turns, limited fetches, human final approval) is still R3, not R2 — unless it becomes a fixed rotation and backtests show no degradation.
3. **If everything is R0/R1, stop.** Give handoff notes (requirement summary, draft rules, data and interfaces, acceptance criteria), recommend the normal product process, and do not force AI in.

## Step 3: evaluation before design (required for R2/R3)

For any part that uses AI, define "what counts as correct" before designing how to build it:

- **Outcome standard**: the expected result is a real business action value (refund / reject / escalate), not a description of the process.
- **Hard rules listed separately**: permissions, amounts, compliance — check each one; any single violation counts as a failure, not averaged into a pass rate.
- **Case-source tiers**: real cases > expert-written > synthetic. Synthetic cases must be labelled and confirmed by a human before they count as evidence.
- **Separate dev and holdout**: holdout is for final acceptance only; never tune on it.
- **Look at intervals, not point estimates**: use pass@k / pass^k with confidence intervals; with fewer than 30 cases, a pass rate is only an order of magnitude.

Before finalizing an R3 plan, the dev set must contain at least one real task case with an actual human-run result. Being able to judge a case without having run it is not an existing baseline. If the baseline is not ready, pause finalization and implementation without changing the R3 path. The user sets the required sample size and representativeness in the evaluation plan.

The scoring script (`tools/grade.py` in this repo) calculates output results mechanically; it does not validate the human-baseline field, which the reviewer must check.

## Three protocol gates

The method uses three "not complete until" protocol structures. The repository does not mechanically enforce them:

1. **Judgment gate (process check)**: the form-factor table must include "why not a simpler path"; a reviewer can check the submitted source.
2. **Termination gate (textual convention)**: when everything is R0/R1, stop and recommend not building; there is no automated check.
3. **Finalization gate (process check)**: a separate read-only reviewer role reviews the plan and leaves a record. This does not guarantee independence of model, session, or input provenance.

## What it produces

After one run you get four things: a list of requirement facts and gaps; a form-factor judgment and rationale for each subtask; (if AI is involved) an executable evaluation plan; and a reviewed plan. Plus the most important possible output: **a termination conclusion that says "this does not need AI".**

## Boundaries

- It does not provide industry answers: business rules, amounts and definitions are always confirmed by a human; the method only guarantees that confirmation happens before code.
- It does not decide for people: whether to build, whether it is worth funding, and acceptance are always human decisions.
- Its experience library (`lessons/`) only accumulates rules that were written down; unwritten lessons will not be surfaced.

---

*This card is the method core of the Zhizhi (ScopeGuard) project. The repo engineers it into a role protocol, stage skills, a read-only reviewer, and runnable evaluation tools.*
