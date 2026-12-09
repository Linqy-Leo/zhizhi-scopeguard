#!/usr/bin/env python3
"""评测打分脚本（通用骨架，不联网，只用 Python 标准库）。

用法：
  python tools/grade.py <cases.csv> <outputs.csv> [--out <results.csv>] [--split dev|holdout|all]

cases.csv   列：id, category, risk_level, expected_outcome, source, input, notes
              可选列 split：dev（开发集，可用来调参）或 holdout（留出集，只用来最后验收，不得用来调参）；
              没有这一列或为空时，视为 dev。
outputs.csv 列：id, trial(可省略，默认 1), outcome, violations(可省略), trace_note(可省略)
              violations 为分号分隔的"硬规则违规名"，没有违规就留空。

判定规则：某次试验的 outcome 与 expected_outcome 完全一致，且没有任何硬规则违规 -> 通过。
没有对应输出的用例，按失败计。

汇总口径（以"用例"为单位，因为各用例相互独立；同一用例的多次试验不是独立样本）：
  pass@k  ：至少一次试验通过的用例占比
  pass^k  ：全部试验都通过的用例占比（要求每次都可靠时看这个）
  试验通过率：所有试验里通过的占比
  95% 置信区间：Wilson 区间，针对 pass^k 的用例占比，样本越小区间越宽
同时按 category 与 risk_level 分组，并单独统计硬规则违规次数。
"""
import argparse
import csv
import math
import os
import sys
from collections import defaultdict

# Windows 中文环境下，输出被重定向/管道捕获时默认用 GBK，中文可能报 UnicodeEncodeError。
# 只在非控制台时切到 UTF-8，避免影响控制台显示。
if not sys.stdout.isatty() and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def wilson(passed, n, z=1.96):
    """Wilson 置信区间。n=0 时返回 (0, 0)。"""
    if n == 0:
        return (0.0, 0.0)
    p = passed / n
    den = 1 + z * z / n
    center = (p + z * z / (2 * n)) / den
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, center - margin), min(1.0, center + margin))


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def pct(x):
    return f"{x * 100:.1f}%"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cases")
    ap.add_argument("outputs")
    ap.add_argument("--out", default="results.csv")
    ap.add_argument("--split", default="all", choices=["all", "dev", "holdout"])
    a = ap.parse_args()

    for p in (a.cases, a.outputs):
        if not os.path.isfile(p):
            print(f"文件不存在：{p}")
            return 2

    cases = {r["id"].strip(): r for r in read_csv(a.cases) if r.get("id", "").strip()}
    for r in cases.values():
        r["split"] = (r.get("split") or "dev").strip().lower() or "dev"
    all_cases = cases
    if a.split != "all":
        cases = {k: v for k, v in all_cases.items() if v["split"] == a.split}
    outputs = read_csv(a.outputs)

    per_case = defaultdict(list)  # id -> [bool, ...]
    rows = []
    unknown = set()
    violation_counter = defaultdict(int)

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
        passed = (actual == expected) and not viol
        per_case[cid].append(passed)
        rows.append({
            "id": cid,
            "trial": (o.get("trial") or "1").strip() or "1",
            "category": c.get("category", ""),
            "risk_level": c.get("risk_level", ""),
            "expected": expected,
            "actual": actual,
            "violations": ";".join(viol),
            "passed": int(passed),
        })

    missing = [cid for cid in cases if cid not in per_case]
    for cid in missing:
        per_case[cid] = [False]
        c = cases[cid]
        rows.append({
            "id": cid, "trial": "-", "category": c.get("category", ""),
            "risk_level": c.get("risk_level", ""),
            "expected": (c.get("expected_outcome") or "").strip(),
            "actual": "(无输出)", "violations": "", "passed": 0,
        })

    def summarize(ids):
        n = len(ids)
        if n == 0:
            return None
        all_pass = sum(1 for i in ids if all(per_case[i]))
        any_pass = sum(1 for i in ids if any(per_case[i]))
        trials = [t for i in ids for t in per_case[i]]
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
        print(f"{title}: 用例 {s['cases']}，试验 {s['trials']}，试验通过率 {pct(s['trial_pass'])}，"
              f"pass@k {pct(s['pass_at_k'])}，pass^k {pct(s['pass_pow_k'])}，"
              f"pass^k 的 95% 区间 {pct(s['ci'][0])}–{pct(s['ci'][1])}")

    all_ids = list(cases.keys())
    print(f"=== 总体（范围：{a.split}）===")
    show("全部", all_ids)

    for field, label in (("category", "按类别"), ("risk_level", "按风险等级"), ("split", "按数据集划分")):
        groups = defaultdict(list)
        for cid in all_ids:
            groups[(cases[cid].get(field) or "(空)").strip() or "(空)"].append(cid)
        print(f"\n=== {label} ===")
        for g in sorted(groups):
            show(g, groups[g])

    print("\n=== 硬规则违规（任何一次都算失败）===")
    if violation_counter:
        for v, k in sorted(violation_counter.items(), key=lambda x: -x[1]):
            print(f"  {v}: {k} 次")
    else:
        print("  无")

    if missing:
        print(f"\n提示：{len(missing)} 条用例没有输出，已按失败计：{', '.join(missing[:10])}"
              + (" ..." if len(missing) > 10 else ""))
    if unknown:
        print(f"提示：outputs 里有 {len(unknown)} 个 id 在 cases 里不存在，已忽略：{', '.join(sorted(unknown)[:10])}")
    n_cases = len(all_ids)
    if n_cases < 30:
        print(f"\n注意：只有 {n_cases} 条用例，通过率的不确定性很大，请看置信区间，不要把它当成精确值。")

    if a.split == "all" and any(c["split"] == "holdout" for c in cases.values()):
        print("\n提醒：结果里包含留出集（holdout）。留出集只用于最后验收，调参和改动请只看 --split dev 的结果。")

    fields = ["id", "trial", "category", "risk_level", "expected", "actual", "violations", "passed"]
    with open(a.out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"\n逐条结果已写入 {a.out}")


if __name__ == "__main__":
    sys.exit(main())
