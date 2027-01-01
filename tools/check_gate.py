#!/usr/bin/env python3
"""知止 ScopeGuard v2 机械结构门禁预检脚本（平台无关，纯 Python 标准库）。

定位说明：本脚本是面向自然语言 Markdown 文档的机械缺项预检（类似代码 linter），
用于卡住缺表、漏列、全 R0/R1 未终止、缺 R3 真实样本与缺评审结论等结构问题；
业务语义质量与真实性仍由 `reviewer` 只读评审与人最终把关。

默认作用于任意目录下的 `.scopeguard/` 状态目录，向下兼容 `projects/<项目名>/`。
覆盖 PM 工作流的两个关键拐点（日常对话与草稿零阻断）：
  --stage plan     拐点 ①：生成正式方案/PRD 前（R0–R3 形态判断、必填依据、全 R0/R1 终止、商业账本定性）
  --stage finalize 拐点 ②：标记定稿交付前（同时核验 triage 与方案、缺失分级默认阻断 fail-closed、三层验证、R3 人工基线、评审记录、状态一致性）
  --stage all      默认：同时运行两项检查

人工显式覆盖机制：
  仅认可环境变量 `SCOPEGUARD_OVERRIDE_REASON` 或目标目录内独立文件 `.scopeguard_override`（纯文本原因），
  绝不解析方案正文 Markdown 里的文字。

退出码：0 = 通过（或已显式人工覆盖）；2 = 门禁阻断或输入缺失。
"""
import argparse
import csv
import json
import os
import re
import sys

if not sys.stdout.isatty() and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

PLACEHOLDERS = {"", "-", "--", "—", "/", "无", "待填", "待补", "待定", "tbd", "n/a", "none", "todo"}
R_TAG_RE = re.compile(r"\bR([0-3])\b", re.I)


def read_text(path):
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        return f.read()


def resolve_base_dir(target):
    if not os.path.isdir(target):
        return None
    sg = os.path.join(target, ".scopeguard")
    has_plan_here = any(os.path.isfile(os.path.join(target, n)) for n in ("方案.md", "plan.md", "design.md", "triage.md"))
    if os.path.isdir(sg) and not has_plan_here:
        return sg
    return target


def find_first_file(base_dir, names):
    for n in names:
        p = os.path.join(base_dir, n)
        if os.path.isfile(p):
            return p
    return None


def get_human_override(base_dir):
    env_reason = (os.environ.get("SCOPEGUARD_OVERRIDE_REASON") or "").strip()
    if env_reason:
        return "env:SCOPEGUARD_OVERRIDE_REASON", env_reason
    override_file = os.path.join(base_dir, ".scopeguard_override")
    if os.path.isfile(override_file):
        lines = [
            ln.strip()
            for ln in read_text(override_file).splitlines()
            if ln.strip() and not ln.strip().startswith("#")
        ]
        if lines:
            return f"file:{os.path.basename(override_file)}", " ".join(lines)
    return None, None


def parse_markdown_tables(text):
    """提取 Markdown 文档中的所有表格，返回 [{'headers': [...], 'rows': [[...], ...]}]。"""
    tables = []
    lines = text.splitlines()
    i = 0
    while i < len(lines) - 1:
        line = lines[i].strip()
        nxt = lines[i + 1].strip()
        if "|" in line and re.match(r"^\|?[\s:\-|]+\|?$", nxt) and "-" in nxt:
            headers = [c.strip() for c in line.strip("|").split("|")]
            rows = []
            j = i + 2
            while j < len(lines):
                row_line = lines[j].strip()
                if not row_line or "|" not in row_line:
                    break
                cells = [c.strip() for c in row_line.strip("|").split("|")]
                while len(cells) < len(headers):
                    cells.append("")
                rows.append(cells[: len(headers)])
                j += 1
            tables.append({"headers": headers, "rows": rows})
            i = j
            continue
        i += 1
    return tables


def find_triage_table(text):
    for tbl in parse_markdown_tables(text):
        hs = [h.lower() for h in tbl["headers"]]
        has_sub = any(("子任务" in h or "subtask" in h) for h in hs)
        path_idx = next((idx for idx, h in enumerate(hs) if ("路径" in h or "path" in h)), None)
        why_idx = next(
            (idx for idx, h in enumerate(hs) if ("为什么" in h or "左边" in h or "why not" in h or "simpler" in h)),
            None,
        )
        if has_sub and path_idx is not None:
            return tbl, path_idx, why_idx
    return None, None, None


def extract_section(text, heading_patterns):
    """提取匹配标题模式的小节正文（到下一个同级或更高级标题为止）。"""
    lines = text.splitlines()
    for idx, line in enumerate(lines):
        m = re.match(r"^(#{1,6})\s+(.*)$", line.strip())
        if not m:
            continue
        level = len(m.group(1))
        title = m.group(2).strip()
        if any(re.search(pat, title, re.I) for pat in heading_patterns):
            body = []
            for k in range(idx + 1, len(lines)):
                m2 = re.match(r"^(#{1,6})\s+", lines[k].strip())
                if m2 and len(m2.group(1)) <= level:
                    break
                body.append(lines[k])
            return "\n".join(body).strip()
    return None


def check_r3_baseline_csv(cases_path):
    if not cases_path or not os.path.isfile(cases_path):
        return False, "缺少 evals/cases.csv 文件"
    with open(cases_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        qualified = []
        for r in reader:
            split = (r.get("split") or "dev").strip().lower() or "dev"
            src = (r.get("source") or "").strip().lower()
            outcome = (r.get("manual_baseline_outcome") or "").strip()
            if split == "dev" and src == "real" and outcome:
                qualified.append((r.get("id") or "").strip())
    if qualified:
        return True, f"dev 集含 {len(qualified)} 条真实人工基线记录（{', '.join(qualified[:5])}）"
    return False, "dev 集缺少 source=real 且 manual_baseline_outcome 非空的真实人工运行记录"


def inspect_triage(text):
    """解析形态判断表，返回 (blocks, warns, passes, path_set)。"""
    blocks, warns, path_set = [], [], set()
    tbl, path_idx, why_idx = find_triage_table(text)
    if not tbl:
        blocks.append("缺少 R0–R3 形态判断表（需包含“子任务”与“路径”列）。")
        return blocks, warns, [], path_set
    if why_idx is None:
        blocks.append("形态判断表缺少“为什么不是更左边的路径”列。")
        return blocks, warns, [], path_set

    data_rows = [r for r in tbl["rows"] if any(c.strip() for c in r)]
    if not data_rows:
        blocks.append("形态判断表无数据行，尚未完成子任务分级。")
        return blocks, warns, [], path_set

    missing_why = []
    missing_path = []
    for idx, row in enumerate(data_rows, 1):
        p_cell = row[path_idx]
        w_cell = row[why_idx].strip()
        tags = {f"R{m}" for m in R_TAG_RE.findall(p_cell)}
        if not tags:
            missing_path.append(idx)
        else:
            path_set.update(tags)
        if w_cell.lower() in PLACEHOLDERS:
            missing_why.append(idx)

    pass_msgs = []
    if missing_path:
        blocks.append(f"形态判断表第 {missing_path} 行未标明有效路径（R0/R1/R2/R3）。")
    if missing_why:
        blocks.append(f"形态判断表第 {missing_why} 行未填写“为什么不是更左边的路径”。")
    if not missing_path and not missing_why:
        pass_msgs.append(f"形态判断表完整（{len(data_rows)} 个子任务，含路径：{', '.join(sorted(path_set))}）。")
    return blocks, warns, pass_msgs, path_set


def resolve_triage_paths(plan_text, triage_text):
    """同时扫描 triage.md 与 方案.md，合并识别到的 R0–R3 路径集合。"""
    combined_paths = set()
    for src in (triage_text, plan_text):
        if src:
            _, _, _, ps = inspect_triage(src)
            combined_paths.update(ps)
    return combined_paths


def check_business_ledger(text):
    """轻量机械预检：检查非标题正文中是否选定了账本归口行，并写了非空壳的归因或成本说明。"""
    body_lines = [
        ln.strip()
        for ln in text.splitlines()
        if ln.strip() and not ln.strip().startswith("#") and not ln.strip().startswith("|")
    ]
    body = "\n".join(body_lines)

    has_choice = bool(re.search(r"(省成本|控风险|提决策|拉收入|cost reduction|risk|revenue)", body, re.I))
    # 防止仅填模板空标题（如“- 归因链路：”）或只写“商业账本 ROI 归因”三个空词即放行
    substantive_attrib = False
    for ln in body_lines:
        if re.search(r"(归因|不减员|单成功任务|单任务成本|cost_calc|ROI|成本|attribution)", ln, re.I):
            cleaned = re.sub(r"^[-*•\s]*", "", ln)
            if "：" in cleaned or ":" in cleaned:
                val = re.split(r"[:：]", cleaned, maxsplit=1)[1].strip()
                if val.lower() not in PLACEHOLDERS and len(val) >= 4:
                    substantive_attrib = True
                    break
            else:
                stripped = re.sub(r"(商业账本|检查|ROI|归因|成本|省成本|控风险|拉收入|[\s：:，,。./\-])", "", cleaned, flags=re.I)
                if len(stripped) >= 4:
                    substantive_attrib = True
                    break

    if has_choice and substantive_attrib:
        return True, "商业账本机械预检通过（已明确账本归口行并含归因/成本说明）。"
    missing = []
    if not has_choice:
        missing.append("动经营账本哪一行（省成本/控风险提决策/拉收入）")
    if not substantive_attrib:
        missing.append("非空的归因链路或单任务成本说明")
    return False, f"商业账本预检未通过，缺少：{'、'.join(missing)}。"


def run_stage_plan(base_dir, plan_text, triage_text):
    blocks, warns, passes = [], [], []
    src_text = triage_text if (triage_text and find_triage_table(triage_text)[0]) else plan_text
    if not src_text:
        blocks.append("未找到形态判断或方案文件（方案.md / plan.md / triage.md）。")
        return blocks, warns, passes, set()

    t_blocks, t_warns, t_passes, path_set = inspect_triage(src_text)
    blocks.extend(t_blocks)
    warns.extend(t_warns)
    passes.extend(t_passes)

    if path_set and path_set.issubset({"R0", "R1"}):
        blocks.append("所有子任务均为 R0/R1，触发终止门禁：应输出移交要点并走常规软件流程，禁止进入 AI 正式方案/PRD。")
    elif path_set:
        combined = (triage_text or "") + "\n" + (plan_text or "")
        ok_ledger, msg_ledger = check_business_ledger(combined)
        if ok_ledger:
            passes.append(msg_ledger)
        else:
            blocks.append(msg_ledger)

    return blocks, warns, passes, path_set


def run_stage_finalize(base_dir, plan_text, triage_text, status_path, path_set, cases_override):
    blocks, warns, passes = [], [], []
    if not plan_text:
        blocks.append("缺少正式方案文件（方案.md / plan.md），无法定稿。")
        return blocks, warns, passes

    # 同时从 triage.md 与 方案.md 解析分级；若仍缺失则 fail-closed 阻断，避免静默跳过评测检查
    if not path_set:
        path_set = resolve_triage_paths(plan_text, triage_text)
    if not path_set:
        blocks.append("未在 方案.md 或 triage.md 中找到有效的 R0–R3 形态判断表，无法确认评测与 R3 基线要求（默认阻断）。")
        return blocks, warns, passes

    if path_set.issubset({"R0", "R1"}):
        blocks.append("所有子任务均为 R0/R1，触发终止门禁，不应作为 AI 方案定稿。")

    # 1. R2/R3 三层评测口径检查
    if path_set.intersection({"R2", "R3"}):
        eval_sec = extract_section(plan_text, [r"评测", r"三层验证", r"eval"])
        if not eval_sec:
            blocks.append("方案含 R2/R3 但缺少评测章节（三层验证与评测）。")
        else:
            has_base = bool(re.search(r"(底线层|硬规则|baseline)", eval_sec, re.I))
            has_biz = bool(re.search(r"(业务层|用例|pass\^k|business|样本)", eval_sec, re.I))
            if not has_base or not has_biz:
                blocks.append("评测章节未同时覆盖底线层（硬规则）与业务层（用例/指标）口径。")
            else:
                passes.append("已定义 R2/R3 底线层与业务层评测口径。")
            if not re.search(r"(专家层|盲测|采纳率|expert)", eval_sec, re.I):
                warns.append("未写明是否涉及专家层（盲测对比/业务采纳率）；若非主观类任务可忽略。")

    # 2. R3 人工基线强校验
    if "R3" in path_set:
        cases_path = cases_override or find_first_file(base_dir, ["evals/cases.csv", "cases.csv"])
        ok_r3, msg_r3 = check_r3_baseline_csv(cases_path)
        if ok_r3:
            passes.append(f"R3 人工基线通过：{msg_r3}。")
        else:
            blocks.append(f"R3 人工基线未就绪：{msg_r3}。")

    # 3. 独立只读评审记录检查
    rev_sec = extract_section(plan_text, [r"评审记录", r"review"])
    if not rev_sec:
        blocks.append("方案缺少「评审记录」章节，未过定稿门禁。")
    else:
        conc_match = re.search(r"(?:结论|conclusion)\s*[:：]\s*(.+)", rev_sec, re.I)
        if not conc_match:
            blocks.append("「评审记录」缺少明确的评审结论行（结论：可交付 / 需修订 / 不可交付）。")
        else:
            conc = conc_match.group(1).strip()
            if conc.lower() in PLACEHOLDERS or ("可交付" in conc and "不可交付" in conc):
                blocks.append(f"评审结论未达可交付状态（当前：{conc}）。")
            elif any(bad in conc for bad in ("不可交付", "需修订", "输入不完整", "待评审", "待复评")):
                blocks.append(f"评审结论未通过定稿门禁（当前：{conc}）。")
            elif re.search(r"(可交付|approved|pass)", conc, re.I):
                passes.append(f"独立评审记录有效（结论：{conc}）。")
            else:
                blocks.append(f"无法识别的评审结论（{conc}），请明确标注“可交付 / 需修订 / 不可交付”。")

    # 4. 项目状态一致性检查
    if not status_path:
        blocks.append("缺少项目状态文件（status.md 或 state.json），无法核对阶段一致性。")
    else:
        if status_path.endswith(".json"):
            try:
                st = json.loads(read_text(status_path))
                stage = str(st.get("stage") or st.get("当前阶段") or "").strip()
            except Exception as e:
                blocks.append(f"state.json 解析失败：{e}")
                stage = ""
        else:
            st_txt = read_text(status_path)
            m = re.search(r"当前阶段\s*[:：]\s*(.+)", st_txt)
            stage = m.group(1).strip() if m else ""
        if not stage:
            blocks.append(f"{os.path.basename(status_path)} 未填写当前阶段。")
        elif any(early in stage for early in ("接需求", "形态判断")) and "/" not in stage:
            blocks.append(f"项目状态仍停留在早期阶段（{stage}），与定稿交付不一致。")
        elif "待复评" in stage or "待评审" in stage:
            blocks.append(f"项目状态标注未完成复评/评审（{stage}），禁止定稿。")
        else:
            passes.append(f"状态文件阶段检查通过（{os.path.basename(status_path)}：{stage}）。")

    return blocks, warns, passes


def main():
    ap = argparse.ArgumentParser(description="ScopeGuard v2 机械结构门禁预检脚本")
    ap.add_argument("target_dir", help="工作目录、.scopeguard 目录或 projects/<项目> 目录")
    ap.add_argument("--stage", default="all", choices=["plan", "finalize", "all"], help="检查拐点")
    ap.add_argument("--cases", default=None, help="可选：显式指定 evals/cases.csv 路径")
    ap.add_argument("--json", action="store_true", dest="as_json", help="以 JSON 格式输出供 Hook 调用")
    a = ap.parse_args()

    base_dir = resolve_base_dir(a.target_dir)
    if not base_dir:
        msg = f"目录不存在：{a.target_dir}"
        if a.as_json:
            print(json.dumps({"status": "BLOCK", "blocks": [msg], "warns": [], "passes": []}, ensure_ascii=False))
        else:
            print(f"[BLOCK] {msg}")
        return 2

    plan_path = find_first_file(base_dir, ["方案.md", "plan.md", "design.md"])
    triage_path = find_first_file(base_dir, ["triage.md", "形态判断.md"])
    status_path = find_first_file(base_dir, ["status.md", "state.json"])

    plan_text = read_text(plan_path) if plan_path else ""
    triage_text = read_text(triage_path) if triage_path else ""

    blocks, warns, passes = [], [], []
    path_set = set()

    if a.stage in ("plan", "all"):
        b, w, p, path_set = run_stage_plan(base_dir, plan_text, triage_text)
        blocks.extend(b)
        warns.extend(w)
        passes.extend(p)

    if a.stage in ("finalize", "all"):
        b, w, p = run_stage_finalize(base_dir, plan_text, triage_text, status_path, path_set, a.cases)
        blocks.extend(b)
        warns.extend(w)
        passes.extend(p)

    override_src, override_reason = get_human_override(base_dir)
    overridden = bool(blocks and override_src)
    status = "PASS" if not blocks else ("OVERRIDDEN" if overridden else "BLOCK")

    payload = {
        "target_dir": base_dir,
        "stage": a.stage,
        "status": status,
        "passes": passes,
        "warns": warns,
        "blocks": blocks,
        "override": {"source": override_src, "reason": override_reason} if overridden else None,
    }

    if a.as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"=== ScopeGuard 门禁预检（目录：{base_dir} | 拐点：{a.stage} | 结果：{status}）===")
        for p in passes:
            print(f"  [PASS]  {p}")
        for w in warns:
            print(f"  [WARN]  {w}")
        for b in blocks:
            tag = "[OVERRIDDEN]" if overridden else "[BLOCK]"
            print(f"  {tag} {b}")
        if overridden:
            print(f"\n人工显式覆盖生效（来源：{override_src} | 原因：{override_reason}）")

    return 0 if status in ("PASS", "OVERRIDDEN") else 2


if __name__ == "__main__":
    sys.exit(main())
