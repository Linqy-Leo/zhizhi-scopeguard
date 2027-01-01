#!/usr/bin/env python3
"""商业账本与成本计算器（v2）：让数字由代码算，不由模型心算。

纯 Python 标准库，不联网，100% 向下兼容 v1 的 cost-inputs.json。

用法：python tools/cost_calc.py <cost-inputs.json>

输入文件示例（价格必须由用户提供或从官方定价页核实，脚本不内置任何价格）：
{
  "accounting_line": "cost",               // 可选：cost(省成本) | risk(控风险提决策) | revenue(拉收入)
  "tasks_per_day": 2000,
  "turns_per_task": {"p50": 5, "p95": 12},
  "input_tokens_per_turn": 3000,
  "output_tokens_per_turn": 300,
  "price_per_million_tokens": {"input": null, "output": null, "source": "", "date": ""},
  "retry_loss_rate": 0.1,                  // 可选：失败/格式重试额外模型消耗比例，默认 0
  "tool_cost_per_task": 0,
  "ops_cost_per_day": 0,                   // 可选：日运维/工程摊销，默认 0
  "escalation_rate": 0.2,
  "task_success_rate": 0.9,                // 自主路径成功率
  "human_cost_per_task": null,             // 转人工兜底单次成本
  "human_review_minutes_per_task": null,   // 可选：全量/抽检摊到每单的人工审校分钟数
  "human_hourly_cost": null,               // 可选：审校人力时薪（与上项相乘折算审校费）
  "human_review_cost_per_task": null,      // 可选：直接指定单任务人工审校费（优先于分钟折算）
  "human_baseline_cost_per_task": null,    // 现有纯人工单任务成本
  "value_per_successful_task": null
}
"""
import json
import os
import sys

if not sys.stdout.isatty() and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ACCOUNTING_NOTES = {
    "cost": "省成本（替代重复人力）——提醒：若团队不减员，省工时不等于当月省现金，须按产能增量或响应提速核算。",
    "risk": "控风险 / 提决策——提醒：重点追踪漏报/误判减少量与一线业务采纳率，未采纳则账面价值为零。",
    "revenue": "拉收入（转化或投放 ROI）——提醒：须明确归因链路，证明增量来自本产品而非大盘波动。",
}


def f(d, k, default=None):
    v = d.get(k, default)
    return v if v is not None else default


def money(x):
    return "未算（缺价格）" if x is None else f"{x:.4f}"


def compute_review_cost(d):
    direct = d.get("human_review_cost_per_task")
    if direct is not None:
        return float(direct)
    mins = d.get("human_review_minutes_per_task")
    hourly = d.get("human_hourly_cost")
    if mins is not None and hourly is not None:
        return float(mins) / 60.0 * float(hourly)
    return 0.0


def task_cost(turns, tin, tout, pin, pout, tool, retry_loss=0.0, ops_per_task=0.0):
    tokens = turns * (tin + tout) * (1.0 + retry_loss)
    if pin is None or pout is None:
        return tokens, None
    model_cost = turns * (tin * pin + tout * pout) / 1e6 * (1.0 + retry_loss)
    return tokens, model_cost + tool + ops_per_task


def report(d, label="基准", esc=None, turn_mult=1.0):
    pr = d.get("price_per_million_tokens") or {}
    pin, pout = pr.get("input"), pr.get("output")
    tin = float(f(d, "input_tokens_per_turn", 0))
    tout = float(f(d, "output_tokens_per_turn", 0))
    tool = float(f(d, "tool_cost_per_task", 0))
    retry_loss = float(f(d, "retry_loss_rate", 0))
    tasks_day = d.get("tasks_per_day")
    ops_day = float(f(d, "ops_cost_per_day", 0))
    ops_per_task = (ops_day / float(tasks_day)) if (ops_day and tasks_day) else 0.0

    esc = float(f(d, "escalation_rate", 0)) if esc is None else float(esc)
    succ = d.get("task_success_rate")
    human = d.get("human_cost_per_task")
    review_cost = compute_review_cost(d)

    print(f"--- {label} ---")
    res_agent = {}
    res_allin = {}
    for pct_name, turns in (d.get("turns_per_task") or {}).items():
        turns_eff = float(turns) * turn_mult
        tokens, agent_cost = task_cost(turns_eff, tin, tout, pin, pout, tool, retry_loss, ops_per_task)
        res_agent[pct_name] = agent_cost
        extra_note = f"（含重试损耗 {retry_loss:.0%}）" if retry_loss > 0 else ""
        print(f"{pct_name}: {turns_eff:g} 轮，约 {tokens:,.0f} token/任务{extra_note}，Agent 侧单任务成本 {money(agent_cost)}")
        if agent_cost is not None:
            fallback = esc * float(human) if human is not None else 0.0
            allin = agent_cost + review_cost + fallback
            res_allin[pct_name] = allin
            if human is not None or review_cost > 0:
                parts = []
                if review_cost > 0:
                    parts.append(f"人工审校 {review_cost:.4f}")
                if human is not None:
                    parts.append(f"转人工兜底 {fallback:.4f}（转人工率 {esc:.0%}）")
                print(f"     全口径单任务总成本 {money(allin)}（含 {' + '.join(parts)}）")
            if succ is not None:
                auto = (1.0 - esc) * float(succ)
                if auto > 0:
                    print(
                        f"     自主成功率 {auto:.1%} | 每次自主成功成本：Agent 侧 {money(agent_cost / auto)}"
                        + (f"，全口径总成本 {money(allin / auto)}" if (human is not None or review_cost > 0) else "")
                    )
                if human is not None:
                    e2e = auto + esc
                    if e2e > 0:
                        print(f"     端到端解决率（假设转人工均解决）{e2e:.1%} | 每次成功全口径总成本 {money(allin / e2e)}")

    if tasks_day and res_agent.get("p50") is not None:
        p50_all = res_allin.get("p50", res_agent["p50"])
        p95_all = res_allin.get("p95", res_agent.get("p95"))
        print(
            f"日总成本（全口径按 p50 估）：{tasks_day * p50_all:.2f}；（按 p95 估）："
            + (f"{tasks_day * p95_all:.2f}" if p95_all is not None else "未算")
        )

    base = d.get("human_baseline_cost_per_task")
    if base is not None and res_allin.get("p50") is not None:
        p50_all = res_allin["p50"]
        delta = float(base) - p50_all
        verdict = f"单任务净省 {delta:.4f}" if delta >= 0 else f"单任务反超人工 {-delta:.4f}（成本倒挂）"
        print(f"对比现有纯人工单任务成本 {base}：全口径总成本 {money(p50_all)}（p50）→ {verdict}")

    val = d.get("value_per_successful_task")
    if val is not None and res_allin.get("p50") is not None and succ is not None:
        auto = (1.0 - esc) * float(succ)
        if auto > 0:
            per = res_allin["p50"] / auto
            print(
                f"每次自主成功的价值 {val} vs 全口径成本 {money(per)}："
                + ("成本高于价值，需明确是否战略亏损" if per > float(val) else "价值覆盖全口径成本")
            )
    return res_allin


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    if not os.path.isfile(sys.argv[1]):
        print(f"输入文件不存在：{sys.argv[1]}")
        return 2
    with open(sys.argv[1], encoding="utf-8-sig") as fh:
        d = json.load(fh)

    acct = (d.get("accounting_line") or "").strip().lower()
    if acct in ACCOUNTING_NOTES:
        print(f"商业账本归口：{ACCOUNTING_NOTES[acct]}\n")

    pr = d.get("price_per_million_tokens") or {}
    if pr.get("input") is None or pr.get("output") is None:
        print("注意：没有提供价格，只能输出 token 数。请用户提供，或从官方定价页核实后填入，并写明 source 和 date。\n")
    else:
        print(f"价格来源：{pr.get('source') or '未填'}，日期：{pr.get('date') or '未填'}\n")

    report(d)
    print()
    report(d, "敏感性：轮数 ×2", turn_mult=2.0)
    esc = float(f(d, "escalation_rate", 0))
    print()
    report(d, "敏感性：转人工率 ×2", esc=min(1.0, esc * 2.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
