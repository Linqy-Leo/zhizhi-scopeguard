#!/usr/bin/env python3
"""成本计算器：让数字由代码算，不由模型心算。

用法：python tools/cost_calc.py projects/<项目名>/cost-inputs.json

输入文件示例（价格必须由你提供或从官方定价页核实，脚本不内置任何价格）：
{
  "tasks_per_day": 2000,
  "turns_per_task": {"p50": 5, "p95": 12},
  "input_tokens_per_turn": 3000,
  "output_tokens_per_turn": 300,
  "price_per_million_tokens": {"input": null, "output": null, "source": "", "date": ""},
  "tool_cost_per_task": 0,
  "escalation_rate": 0.2,
  "task_success_rate": 0.9,
  "human_cost_per_task": null,
  "human_baseline_cost_per_task": null,
  "value_per_successful_task": null
}
没填的字段会被跳过，并在输出里说明哪些结论因此算不出来。
定义：
  Agent 单任务成本     = 轮数 × (每轮输入token×输入单价 + 每轮输出token×输出单价)/1e6 + 工具成本
  含人工兜底的单任务成本 = Agent 单任务成本 + 转人工率 × 人工单任务成本
  自动成功率           = (1 - 转人工率) × 任务成功率
  每次自动成功的成本   = Agent 单任务成本 / 自动成功率
"""
import json
import os
import sys

# Windows 中文环境下，输出被重定向/管道捕获时默认用 GBK，中文可能报 UnicodeEncodeError。
# 只在非控制台时切到 UTF-8，避免影响控制台显示。
if not sys.stdout.isatty() and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def f(d, k, default=None):
    v = d.get(k, default)
    return v if v is not None else default


def money(x):
    return "未算（缺价格）" if x is None else f"{x:.4f}"


def task_cost(turns, tin, tout, pin, pout, tool):
    tokens = turns * (tin + tout)
    if pin is None or pout is None:
        return tokens, None
    return tokens, turns * (tin * pin + tout * pout) / 1e6 + tool


def report(d, label="基准", esc=None, turn_mult=1.0):
    pr = d.get("price_per_million_tokens") or {}
    pin, pout = pr.get("input"), pr.get("output")
    tin = f(d, "input_tokens_per_turn", 0)
    tout = f(d, "output_tokens_per_turn", 0)
    tool = f(d, "tool_cost_per_task", 0)
    esc = f(d, "escalation_rate", 0) if esc is None else esc
    succ = f(d, "task_success_rate")
    human = d.get("human_cost_per_task")
    print(f"--- {label} ---")
    res = {}
    for pct, turns in (d.get("turns_per_task") or {}).items():
        turns = turns * turn_mult
        tokens, cost = task_cost(turns, tin, tout, pin, pout, tool)
        res[pct] = cost
        print(f"{pct}: {turns:g} 轮，约 {tokens:,.0f} token/任务，Agent 单任务成本 {money(cost)}")
        if cost is not None:
            if human is not None:
                print(f"     含人工兜底的单任务成本 {money(cost + esc * human)}（转人工率 {esc:.0%}）")
            if succ is not None:
                auto = (1 - esc) * succ
                if auto > 0:
                    print(f"     自动成功率 {auto:.1%}，每次自动成功的成本 {money(cost / auto)}")
    n = d.get("tasks_per_day")
    if n and res.get("p50") is not None:
        print(f"日成本（按 p50 估）：{n * res['p50']:.2f}；（按 p95 估）：" +
              (f"{n * res['p95']:.2f}" if res.get("p95") is not None else "未算"))
    base = d.get("human_baseline_cost_per_task")
    if base is not None and res.get("p50") is not None and human is not None:
        print(f"对比现有人工单任务成本 {base}：含兜底的 Agent 单任务成本 {money(res['p50'] + esc * human)}（p50）")
    val = d.get("value_per_successful_task")
    if val is not None and res.get("p50") is not None and succ is not None and (1 - esc) * succ > 0:
        per = res["p50"] / ((1 - esc) * succ)
        print(f"每次自动成功的价值 {val} vs 成本 {money(per)}：" + ("成本高于价值，需明确这是有意为之" if per > val else "价值覆盖成本"))
    return res


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    if not os.path.isfile(sys.argv[1]):
        print(f"输入文件不存在：{sys.argv[1]}")
        return 2
    with open(sys.argv[1], encoding="utf-8-sig") as fh:
        d = json.load(fh)
    pr = d.get("price_per_million_tokens") or {}
    if pr.get("input") is None or pr.get("output") is None:
        print("注意：没有提供价格，只能输出 token 数。请用户提供，或从官方定价页核实后填入，并写明 source 和 date。\n")
    else:
        print(f"价格来源：{pr.get('source') or '未填'}，日期：{pr.get('date') or '未填'}\n")
    report(d)
    print()
    report(d, "敏感性：轮数 ×2", turn_mult=2.0)
    esc = f(d, "escalation_rate", 0)
    print()
    report(d, "敏感性：转人工率 ×2", esc=min(1.0, esc * 2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
