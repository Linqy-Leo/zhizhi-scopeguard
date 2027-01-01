#!/usr/bin/env python3
"""评测打分脚本（v2：支持三层验证分组、端到端/自主双分母口径与 R3 人工基线强校验）。

纯 Python 标准库，不联网，100% 向下兼容 v1 的 cases.csv / outputs.csv 格式。

用法：
  python tools/grade.py <cases.csv> <outputs.csv> [--out <results.csv>] [--split dev|holdout|all] [--require-r3-baseline]

cases.csv   必填列：id, category, risk_level, expected_outcome, source, input, notes
            可选列：
              split                   dev（开发集，默认）或 holdout（留出集，只用于验收）
              eval_layer              baseline（底线层）| business（业务层，默认）| expert（专家层）
              manual_baseline_outcome R3 人工实际运行结果（配合 --require-r3-baseline 校验）

outputs.csv 必填列：id, outcome
            可选列：
              trial       试验序号（默认 1）
              violations  分号分隔的底线层硬规则违规名，任何一次违规判该次试验失败
              escalated   1/true/yes 表示该次试验经转人工完成（用于并列输出端到端与自主双分母口径）
              trace_note  轨迹备注
"""
import argparse
import csv
import math
import os
import sys
from collections import defaultdict

if not sys.stdout.isatty() and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def wilson(passed, n, z=1.96):
    """Wilson 95% 置信区间。n=0 时返回 (0, 0)。"""
    if n == 0:
        return (0.0, 0.0)
    p = passed / n
    den = 1 + z * z / n
    center = (p + z * z / (2 * n)) / den
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, center - margin), min(1.0, center + margin))


def read_csv_with_headers(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = list(reader.fieldnames or [])
        return headers, list(reader)


def is_truthy(val):
    return str(val or "").strip().lower() in {"1", "true", "yes", "y", "是"}


def pct(x):
    return f"{x * 100:.1f}%"


def check_r3_human_baseline(all_cases):
    """检查 dev 集是否至少包含 1 条 source=real 且 manual_baseline_outcome 非空的记录。"""
    qualified = []
    for cid, row in all_cases.items():
        if row["split"] != "dev":
            continue
        src = (row.get("source") or "").strip().lower()
        outcome = (row.get("manual_baseline_outcome") or "").strip()
        if src == "real" and outcome:
            qualified.append(cid)
    return qualified


def main():
    ap = argparse.ArgumentParser(description="ScopeGuard v2 评测打分脚本")
    ap.add_argument("cases", help="cases.csv 路径")
    ap.add_argument("outputs", help="outputs.csv 路径")
    ap.add_argument("--out", default="results.csv", help="逐条结果输出路径")
    ap.add_argument("--split", default="all", choices=["all", "dev", "holdout"], help="数据集切分")
    ap.add_argument(
        "--require-r3-baseline",
        action="store_true",
        help="R3 强校验：dev 集必须至少包含 1 条 source=real 且 manual_baseline_outcome 非空的记录（缺失返回退出码 3）",
    )
    a = ap.parse_args()

    for p in (a.cases, a.outputs):
        if not os.path.isfile(p):
            print(f"文件不存在：{p}")
            return 2

    case_headers, raw_cases = read_csv_with_headers(a.cases)
    out_headers, outputs = read_csv_with_headers(a.outputs)

    has_eval_layer = "eval_layer" in case_headers
    has_escalated_col = "escalated" in out_headers

    all_cases = {}
    for r in raw_cases:
        cid = (r.get("id") or "").strip()
        if not cid:
            continue
        r["split"] = (r.get("split") or "dev").strip().lower() or "dev"
        r["eval_layer"] = (r.get("eval_layer") or "business").strip().lower() or "business"
        all_cases[cid] = r

    cases = all_cases if a.split == "all" else {k: v for k, v in all_cases.items() if v["split"] == a.split}

    per_case = defaultdict(list)          # id -> [bool, ...]（端到端：含正确转人工）
    per_case_auto = defaultdict(list)     # id -> [bool, ...]（自主完成：不含转人工）
    rows = []
    unknown = set()
    violation_counter = defaultdict(int)
    escalated_passed_trials = 0
    auto_passed_trials = 0
    total_trials = 0
    any_escalated_seen = False

    for o in outputs:
        cid = (o.get("id") or "").strip()
        if cid not in cases:
            if cid not in all_cases:
                unknown.add(cid)
            continue
        c = cases[cid]
        expected = (c.get("expected_outcome") or "").strip()
        actual = (o.get("outcome") or "").strip()
        viol = [v.strip() for v in (o.get("violations") or "").split(";") if v.strip()]
        for v in viol:
            violation_counter[v] += 1
        esc = is_truthy(o.get("escalated"))
        if esc:
            any_escalated_seen = True
        passed = (actual == expected) and not viol
        auto_passed = passed and (not esc)

        total_trials += 1
        if passed:
            if esc:
                escalated_passed_trials += 1
            else:
                auto_passed_trials += 1

        per_case[cid].append(passed)
        per_case_auto[cid].append(auto_passed)
        rows.append({
            "id": cid,
            "trial": (o.get("trial") or "1").strip() or "1",
            "eval_layer": c["eval_layer"],
            "category": c.get("category", ""),
            "risk_level": c.get("risk_level", ""),
            "expected": expected,
            "actual": actual,
            "escalated": int(esc),
            "violations": ";".join(viol),
            "passed": int(passed),
        })

    missing = [cid for cid in cases if cid not in per_case]
    for cid in missing:
        per_case[cid] = [False]
        per_case_auto[cid] = [False]
        total_trials += 1
        c = cases[cid]
        rows.append({
            "id": cid,
            "trial": "-",
            "eval_layer": c["eval_layer"],
            "category": c.get("category", ""),
            "risk_level": c.get("risk_level", ""),
            "expected": (c.get("expected_outcome") or "").strip(),
            "actual": "(无输出)",
            "escalated": 0,
            "violations": "",
            "passed": 0,
        })

    def summarize(ids, store=None):
        store = per_case if store is None else store
        n = len(ids)
        if n == 0:
            return None
        all_pass = sum(1 for i in ids if all(store[i]))
        any_pass = sum(1 for i in ids if any(store[i]))
        trials = [t for i in ids for t in store[i]]
        lo, hi = wilson(all_pass, n)
        return {
            "cases": n,
            "trials": len(trials),
            "trial_pass": sum(trials) / len(trials),
            "pass_at_k": any_pass / n,
            "pass_pow_k": all_pass / n,
            "ci": (lo, hi),
        }

    def show(title, ids):
        s = summarize(ids)
        if not s:
            return
        print(
            f"{title}: 用例 {s['cases']}，试验 {s['trials']}，试验通过率 {pct(s['trial_pass'])}，"
            f"pass@k {pct(s['pass_at_k'])}，pass^k {pct(s['pass_pow_k'])}，"
            f"pass^k 的 95% 区间 {pct(s['ci'][0])}–{pct(s['ci'][1])}"
        )

    all_ids = list(cases.keys())
    print(f"=== 总体（范围：{a.split}）===")
    show("全部", all_ids)

    if (has_escalated_col or any_escalated_seen) and total_trials > 0:
        e2e_rate = (auto_passed_trials + escalated_passed_trials) / total_trials
        auto_rate = auto_passed_trials / total_trials
        esc_rate = escalated_passed_trials / total_trials
        auto_case_sum = summarize(all_ids, per_case_auto)
        print("\n=== 双分母口径（转人工不踢出分母）===")
        print(
            f"试验维度（总试验 {total_trials}）：端到端通过率 {pct(e2e_rate)}（含正确转人工 {pct(esc_rate)}）"
            f" | 自主完成率 {pct(auto_rate)}（不含转人工）"
        )
        if auto_case_sum:
            print(
                f"用例维度：自主 pass^k {pct(auto_case_sum['pass_pow_k'])}，"
                f"95% 区间 {pct(auto_case_sum['ci'][0])}–{pct(auto_case_sum['ci'][1])}"
            )

    group_specs = [("category", "按类别"), ("risk_level", "按风险等级（建议按风险拆阈值）"), ("split", "按数据集划分")]
    if has_eval_layer:
        group_specs.insert(0, ("eval_layer", "按三层验证锚点"))

    for field, label in group_specs:
        groups = defaultdict(list)
        for cid in all_ids:
            groups[(cases[cid].get(field) or "(空)").strip() or "(空)"].append(cid)
        print(f"\n=== {label} ===")
        for g in sorted(groups):
            show(g, groups[g])

    print("\n=== 底线层硬规则违规（任何一次都算失败）===")
    if violation_counter:
        for v, k in sorted(violation_counter.items(), key=lambda x: -x[1]):
            print(f"  {v}: {k} 次")
    else:
        print("  无")

    if missing:
        print(
            f"\n提示：{len(missing)} 条用例没有输出，已按失败计：{', '.join(missing[:10])}"
            + (" ..." if len(missing) > 10 else "")
        )
    if unknown:
        print(f"提示：outputs 里有 {len(unknown)} 个 id 在 cases 里不存在，已忽略：{', '.join(sorted(unknown)[:10])}")

    n_cases = len(all_ids)
    if n_cases < 30:
        print(f"\n注意：只有 {n_cases} 条用例，通过率的不确定性很大，请看置信区间，不要把它当成精确值。")

    if a.split == "all" and any(c["split"] == "holdout" for c in cases.values()):
        print("\n提醒：结果里包含留出集（holdout）。留出集只用于最后验收，调参和改动请只看 --split dev 的结果。")

    r3_exit = 0
    if a.require_r3_baseline:
        qualified = check_r3_human_baseline(all_cases)
        print("\n=== R3 人工基线强校验 ===")
        if qualified:
            print(f"通过：dev 集包含 {len(qualified)} 条真实人工基线记录（{', '.join(qualified[:10])}）。")
        else:
            print("阻断：R3 定稿前，dev 集必须至少包含 1 条 source=real 且 manual_baseline_outcome 非空的真实人工运行记录。")
            r3_exit = 3

    fields = ["id", "trial", "category", "risk_level", "expected", "actual", "violations", "passed", "eval_layer", "escalated"]
    with open(a.out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"\n逐条结果已写入 {a.out}")
    return r3_exit


if __name__ == "__main__":
    sys.exit(main())
