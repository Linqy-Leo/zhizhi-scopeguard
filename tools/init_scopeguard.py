#!/usr/bin/env python3
"""在任意工作目录初始化 `.scopeguard/` 正式立项目录（纯 Python 标准库）。

提示：临时轻度咨询只需纯对话，无需运行本脚本；仅正式立项落盘时初始化。

用法：
  python tools/init_scopeguard.py [目标工作目录] [--name "项目名"] [--force]
"""
import argparse
import datetime
import json
import os
import sys

if not sys.stdout.isatty() and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_DIR = os.path.join(REPO_ROOT, "projects", "_template")


def load_template(filename, fallback):
    p = os.path.join(TEMPLATE_DIR, filename)
    if os.path.isfile(p):
        with open(p, encoding="utf-8-sig") as f:
            return f.read()
    return fallback


def write_if_needed(path, content, force=False):
    if os.path.exists(path) and not force:
        return "skipped"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return "created"


def main():
    ap = argparse.ArgumentParser(description="初始化 .scopeguard/ 正式立项状态目录")
    ap.add_argument("target_dir", nargs="?", default=".", help="目标工作目录（默认当前目录）")
    ap.add_argument("--name", default=None, help="项目名称（默认取目标目录名）")
    ap.add_argument("--force", action="store_true", help="覆盖已存在的初始化文件")
    a = ap.parse_args()

    target = os.path.abspath(a.target_dir)
    os.makedirs(target, exist_ok=True)
    project_name = a.name or os.path.basename(target) or "未命名项目"
    today = datetime.date.today().isoformat()
    sg_dir = os.path.join(target, ".scopeguard")

    for sub in ("evals", "materials", "deliverables"):
        os.makedirs(os.path.join(sg_dir, sub), exist_ok=True)

    ctx_tpl = load_template(
        "context.md",
        "# 需求上下文：{{项目名}}\n\n## 用户原话\n\n## 现状（四类）\n\n- 你说的：\n- 我推测的（待确认）：\n- 待确认：\n- 冲突的：\n",
    ).replace("{{项目名}}", project_name)

    status_tpl = load_template(
        "status.md",
        "# 项目状态：{{项目名}}\n\n更新时间：\n当前阶段：接需求\n\n## 已完成\n\n## 下一步\n\n## 待你确认\n\n## 待补信息\n",
    ).replace("{{项目名}}", project_name).replace("更新时间：", f"更新时间：{today}").replace(
        "当前阶段：接需求 / 形态判断 / 评测与方案 / 评审 / 实现 / 复盘", "当前阶段：接需求"
    )

    plan_tpl = load_template(
        "方案.md",
        "# 方案：{{项目名}}\n\n## 4. 形态判断（仅 R0–R3）与商业账本\n\n| 子任务 | 路径性质 | 首版范围 | 为什么不是更左边的路径 | 置信度 | R3 人工基线 |\n|---|---|---|---|---|---|\n",
    ).replace("{{项目名}}", project_name)

    state_json = json.dumps(
        {
            "project": project_name,
            "stage": "接需求",
            "finalized": False,
            "updated_at": today,
            "notes": "仅正式立项落盘使用；临时轻度咨询无需初始化本目录。",
        },
        ensure_ascii=False,
        indent=2,
    ) + "\n"

    results = {
        "context.md": write_if_needed(os.path.join(sg_dir, "context.md"), ctx_tpl, a.force),
        "status.md": write_if_needed(os.path.join(sg_dir, "status.md"), status_tpl, a.force),
        "state.json": write_if_needed(os.path.join(sg_dir, "state.json"), state_json, a.force),
        "方案.md": write_if_needed(os.path.join(sg_dir, "方案.md"), plan_tpl, a.force),
    }

    print(f"已初始化正式立项目录：{sg_dir}（项目：{project_name}）")
    for k, v in results.items():
        print(f"  - {k}: {v}")
    print("提示：日常讨论与草稿不受拦截；仅在写入 .scopeguard/deliverables/ 或将状态标记定稿时触发门禁校验。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
