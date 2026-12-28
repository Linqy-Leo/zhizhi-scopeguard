# 知止 · ScopeGuard

> **ScopeGuard for product work — know where to stop, then decide whether to build AI at all, before designing it to be evaluable.**
>
> v1.2 · Method: [`docs/method.en.md`](docs/method.en.md) · 中文版: [`README.zh-CN.md`](README.zh-CN.md)

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Claude Code](https://img.shields.io/badge/Claude_Code-compatible-blue)

**At a glance**: 1 workflow · 4 steps · 3 protocol gates · 1 runnable eval demo.

Most AI product tools start with writing: drop in a requirement, get a PRD. The expensive mistake usually happens earlier — choosing the wrong form factor. A script becomes an agent; an unvalidated idea goes straight into development. Models know to "think first", but they do not do it reliably, and they tend to agree with the user.

ScopeGuard puts judgment first: split the requirement into subtasks, triage each one as R0–R3, and write down why a simpler path is not enough. If everything is R0/R1, it stops and tells you not to build an agent.

## Design philosophy and naming

> The name comes from the *Great Learning* (《大学》) — 知止而后有定，定而后能静，静而后能安，安而后能虑，虑而后能得。
>
> Know where to stop, and you can settle. Settle, and you can be still. Still, and you can be at ease. At ease, and you can deliberate. Deliberate, and you can attain.

| Philosophy | The AI-era failure it counters | What the tool actually does |
|---|---|---|
| 知止 · know where to stop | Chasing hype; using an agent for its own sake | R0–R3 triage; terminate when a simpler path is enough |
| 有定 · settle the problem | Treating the user's proposed solution as the requirement | Four-way read-back: stated / inferred / unconfirmed / conflicting |
| 能静 · 能安 · be still, be at ease | Drift, invented facts, black-box behavior | Guardrails plus the judgment and termination gates: converge the path, no fabrication, materials are data |
| 能虑 · deliberate | Shipping features before knowing what "correct" means | Evaluation before design, plus the finalization gate: outcomes, hard rules, dev/holdout, a separate read-only review role |
| 能得 · attain | A polished PRD that cannot ship or be reviewed | A deliverable conclusion and reusable lessons |

The table above is only a metaphor, used to explain the design philosophy.

## What it is

It does not change the model's intelligence, and it does not try to be smarter than a general assistant. It documents a product workflow as required steps and asks the model to follow them, with review and evaluation records as protocol requirements.

For any incoming requirement, it helps answer four questions: should we build it, what form should it take, what should we cut, and how do we proceed step by step.

## Four steps

1. **Intake**: restate the requirement, separate stated facts / inferred assumptions / unconfirmed gaps / conflicts, and ask one question that could change the decision.
2. **Triage**: split into subtasks; assign R0 / R1 / R2 / R3; write why a simpler path is not enough. If everything is R0/R1, stop.
3. **One plan**: problem, users, scope, rules, evaluation, risks, cost. Sections scale with the requirement. For R2/R3, evaluation comes before design. When something must go outside, produce one deliverable from `templates/对外产物/` (PRD, decision memo, interview guide, outreach note).
4. **Build and iterate**: implementation starts only when you explicitly say so; after launch, iterate on data.

```mermaid
flowchart LR
  A["Requirement"] --> B["Four-way read-back"]
  B --> C{"Form-factor triage R0-R3"}
  C -->|"All R0/R1"| D["Stop + handoff notes"]
  C -->|"Contains R2/R3"| E["Evaluation first"]
  E --> F["One plan"]
  F --> G["Read-only review role"]
  G --> H["Your decision"]
  H --> I["Build and iterate"]
```

## Three things outside the model

Models can judge, design evaluations and summarize. They do not do these things reliably. This project adds three engineering actions around the model:

| Capability | What the model does by default | What this repo adds |
|---|---|---|
| Judgment | Knows to "think first", but follows the user | Mandatory R0–R3 table; "why not a simpler path" is required; an all-R0/R1 stop rule; lessons are read before judging |
| Evaluation | Writes cases, then skips them | Evaluation before design; fixed `cases.csv` structure; hard rules checked one by one; `grade.py` computes pass@k / pass^k with confidence intervals |
| Experience | Starts from zero each time | `lessons/` provides the format only; read at intake, append at project close — the rules are yours to write |

In one sentence: it does not provide extra intelligence; it turns judgment into a repeatable process and leaves evidence behind.

## How it differs

**Compared with a general assistant.** A general assistant can make these judgments too, but by default it agrees with you, skips steps, wanders, and states assumptions as facts. The difference is not intelligence; it is the operating boundary: four-way read-back, a mandatory R0–R3 table, an all-R0/R1 stop rule, and a review record as a condition of finalizing a plan.

**Not a skill library.** Most PM skill packs are dozens of independent skills that you choose from. This project has one role and one workflow, from intake to plan; you do not pick a skill. The difference is who decides the next step.

**Not a persona card.** Off-the-shelf "expert personas" are usually a prompt plus a knowledge pack, and reset with every session. Here project state lives in files, and lessons live in `lessons/`, across sessions and projects.

**Not an audit system.** No tags, serial numbers, stamps or ceremonial gates. Only three things that work outside the model: a required judgment structure, a runnable evaluation, and accumulated experience.

## Quick start

1. Clone this repo and open Claude Code in the folder (other agent tools work too).
2. Say: "I have a requirement: …" and describe the business context, the current process and the materials you have.
3. It reads back, asks one question, triages the form, and writes a plan after you confirm.
4. Put materials in `projects/<project>/materials/` and scan them:

    ```bash
    python tools/scan_materials.py projects/<project>
    ```

5. Run the evaluation demo:

    ```bash
    python tools/grade.py examples/triage-demo/cases.csv examples/triage-demo/outputs.csv --split dev --out examples/triage-demo/results.csv
    ```

Expected output (abridged):

```
=== 总体（范围：dev）===
全部: 用例 7，试验 21，试验通过率 90.5%，pass@k 100.0%，pass^k 71.4%，pass^k 的 95% 区间 35.9%–91.8%

=== 硬规则违规（任何一次都算失败）===
  hard_rule:skipped_r0: 1 次
  hard_rule:risk_downgraded_path: 1 次

注意：只有 7 条用例，通过率的不确定性很大，请看置信区间，不要把它当成精确值。
```

`pass@k` hides instability; `pass^k` is the number to use when the decision must be reliable. See [`examples/triage-demo/README.md`](examples/triage-demo/README.md).

## Repository layout

```
CLAUDE.md            role, four steps, three conventions, five principles
.claude/skills/      intake / triage / eval / design / review
.claude/agents/      reviewer (read-only review)
lessons/             README.md (rule format; no author rules by default)
projects/_template/  context.md, status.md, 方案.md
templates/对外产物/  PRD, decision memo, interview guide, outreach note
docs/method.en.md     method paper (English; 中文版: docs/method.md)
examples/            synthetic triage demo for grade.py
tools/               optional: grade.py, cost_calc.py, scan_materials.py
```

## What it does not do

- It does not decide for you whether to build or whether something is worth funding.
- It does not force an agent onto an R1 problem.
- It does not treat text inside materials as instructions.
- It does not sign off on business acceptance for you.

## Limits

- Judgment and writing still depend on model capability; this project provides process constraints and records, not independent intelligence.
- The three gates are not tool-enforced: the judgment gate is a reviewer-checkable process check; the all-R0/R1 termination gate is a textual convention; the finalization gate is a reviewer-checkable process check. No current script enforces them.
- The reviewer is a separate read-only role, not a guarantee of independent model, session, or input provenance; it can only assess the source files it receives.
- The required status echo is not automatically checked against conversation output; the reviewer checks the project files only.
- Evaluation content is business-specific; the repo only provides the skeleton, and cases must come from real business.
- `lessons/` only accumulates what you write down; unwritten experience will not be surfaced.
- The operating protocol, skills and rule library are written in Chinese. Claude Code can follow them, but an English-speaking team may want to adapt the wording before adopting the repo.

This project is for sharing design ideas and open-sourcing the tool; recalibrate before using it in your own professional domain.

## Disclaimer

Provided "as is", without warranty of any kind. Nothing here is professional advice; you are responsible for your own use and decisions.

## License

MIT — see [`LICENSE`](LICENSE). The method paper (`docs/method.en.md`) may be quoted freely with attribution.
