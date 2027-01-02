#!/usr/bin/env python3
"""Claude Code 轻量分层门禁 Hook 适配脚本（纯 Python 标准库）。

定位说明：本脚本是低摩擦的工作流护栏（覆盖 Write/Edit/MultiEdit 及常见 Bash/MCP Shell 写命令），
并非操作系统级安全沙箱；若 Agent 拥有无限制终端权限，强安全隔离仍依赖宿主机权限边界。

协议对齐（Claude Code PreToolUse / PostToolUse）：
- PreToolUse 阻断：仅向 stderr 输出清晰中文原因（不混写 stdout），并返回退出码 2，确保宿主完整透出给用户与模型；
- PostToolUse 软提示：向 stdout 输出 `hookSpecificOutput.additionalContext` JSON，返回退出码 0（永不阻断）。

行为边界：
1. 非 `.scopeguard/` 目录下的常规编辑、草稿与命令：零阻断、零输出；
2. 拦截 Agent 通过文件工具或常见 Shell 写命令创建/改写 `.scopeguard/.scopeguard_override`；
3. `PostToolUse`：编辑 `.scopeguard/evals/` 或 `.scopeguard/方案.md` 后仅输出软检查提示；
4. `PreToolUse`：仅在 PM 两拐点拦截（用户可通过环境变量或手动创建 `.scopeguard_override` 覆盖）。
"""
import json
import os
import re
import subprocess
import sys

for stream in (sys.stdout, sys.stderr):
    if not stream.isatty() and hasattr(stream, "reconfigure"):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
CHECK_GATE = os.path.join(TOOLS_DIR, "check_gate.py")
BASH_WRITE_RE = re.compile(
    r"(>>?|\btee\b|\btouch\b|\bset-content\b|\badd-content\b|\bout-file\b|\bnew-item\b|\bcp\b|\bmv\b|\bcopy\b|\bmove\b|\bsed\s+-i\b|\bpython\b|\bpython3\b|\bpy\b|\bnode\b|\.write\s*\()",
    re.I,
)


def norm_path(p):
    return (p or "").replace("\\", "/")


def join_blocks(blocks):
    return "；".join(str(b).strip().rstrip("。；") for b in (blocks or []) if str(b).strip())


def locate_scopeguard(file_path, cwd):
    """若 file_path 位于某个 .scopeguard/ 目录下，返回 (sg_dir_abs, rel_inside_sg)；否则 (None, None)。"""
    if not file_path:
        return None, None
    full = file_path if os.path.isabs(file_path) else os.path.join(cwd or os.getcwd(), file_path)
    full_norm = norm_path(os.path.abspath(full))
    marker = "/.scopeguard/"
    idx = full_norm.lower().rfind(marker)
    if idx == -1:
        return None, None
    sg_abs = full_norm[: idx + len("/.scopeguard")]
    rel = full_norm[idx + len(marker) :]
    return sg_abs, rel


def locate_scopeguard_from_cmd(cmd, cwd):
    m = re.search(r'(["\']?)([^\s"\']*\.scopeguard)(?:[\\/]|["\']|\s|$)', cmd, re.I)
    if m:
        raw_p = m.group(2)
        p = raw_p if os.path.isabs(raw_p) else os.path.join(cwd or os.getcwd(), raw_p)
        return os.path.abspath(p)
    return os.path.abspath(os.path.join(cwd or os.getcwd(), ".scopeguard"))


def run_gate(sg_dir, stage):
    p = subprocess.run(
        [sys.executable, CHECK_GATE, sg_dir, "--stage", stage, "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    try:
        data = json.loads(p.stdout)
    except Exception:
        data = {
            "status": "BLOCK" if p.returncode != 0 else "PASS",
            "blocks": [p.stdout.strip() or p.stderr.strip()],
            "warns": [],
        }
    return p.returncode, data


def emit_pre_deny(reason):
    """遵循 Claude Code PreToolUse 规范：exit 2 时只向 stderr 输出原因，不混写 stdout。"""
    print(reason, file=sys.stderr)
    return 2


def emit_post_hint(hint):
    payload = {
        "hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": hint,
        }
    }
    print(json.dumps(payload, ensure_ascii=False))
    return 0


def is_bash_tool(tool_name):
    low = (tool_name or "").strip().lower()
    return low == "bash" or low.endswith("__bash")


def is_finalizing_state(rel, content):
    low = rel.lower()
    text = content or ""
    if low == "state.json":
        try:
            obj = json.loads(text)
            if obj.get("finalized") is True:
                return True
            stage = str(obj.get("stage") or obj.get("当前阶段") or "")
            if any(k in stage for k in ("定稿", "实现", "交付", "finalized", "ship")):
                return True
        except Exception:
            if re.search(r'"finalized"\s*:\s*true', text, re.I):
                return True
            if re.search(r'"stage"\s*:\s*"[^"]*(定稿|实现|交付|finalized)', text, re.I):
                return True
    if low == "status.md":
        m = re.search(r"当前阶段\s*[:：]\s*(.+)", text)
        if m and any(k in m.group(1) for k in ("定稿", "实现", "交付", "finalized")):
            return True
    return False


def handle_bash_pre(cmd, cwd):
    if ".scopeguard" not in (cmd or "").lower():
        return 0
    if not BASH_WRITE_RE.search(cmd):
        return 0
    if ".scopeguard_override" in cmd.lower():
        return emit_pre_deny(
            "ScopeGuard 门禁拦截：禁止通过终端命令代写 .scopeguard_override；如需人工覆盖，请由用户本人手动创建该文件或设置环境变量 SCOPEGUARD_OVERRIDE_REASON。"
        )
    sg_dir = locate_scopeguard_from_cmd(cmd, cwd)
    if re.search(r"\.scopeguard[\\/]+deliverables", cmd, re.I):
        rc, data = run_gate(sg_dir, "all")
        if rc != 0:
            reasons = join_blocks(data.get("blocks"))
            return emit_pre_deny(
                f"ScopeGuard 门禁拦截（正式交付前尚有缺项）：{reasons}。请补齐后再交付；如需人工强行放行，请由用户设置环境变量 SCOPEGUARD_OVERRIDE_REASON。"
            )
    if re.search(r"\.scopeguard[\\/]+(state\.json|status\.md)", cmd, re.I) and re.search(
        r"(finalized|定稿|实现|交付)", cmd, re.I
    ):
        rc, data = run_gate(sg_dir, "finalize")
        if rc != 0:
            reasons = join_blocks(data.get("blocks"))
            return emit_pre_deny(
                f"ScopeGuard 定稿门禁拦截（拐点 ②）：{reasons}。请补齐三层验收口径与只读评审记录，或由用户显式覆盖。"
            )
    return 0


def main():
    raw = sys.stdin.read().strip()
    if not raw:
        return 0
    try:
        event = json.loads(raw)
    except Exception:
        return 0

    hook_event = event.get("hook_event_name") or ""
    tool_name = event.get("tool_name") or ""
    tool_input = event.get("tool_input") or {}
    cwd = event.get("cwd") or os.getcwd()

    if hook_event == "PreToolUse" and is_bash_tool(tool_name):
        cmd = str(tool_input.get("command") or tool_input.get("cmd") or "")
        return handle_bash_pre(cmd, cwd)

    if tool_name not in ("Write", "Edit", "MultiEdit"):
        return 0

    file_path = tool_input.get("file_path") or tool_input.get("path") or ""
    sg_dir, rel = locate_scopeguard(file_path, cwd)
    if not sg_dir:
        return 0  # 非 .scopeguard/ 目录，零阻断直接放行

    rel_low = rel.lower()
    incoming = str(tool_input.get("content") or tool_input.get("new_string") or "")

    # 1. 拦阻 Agent 自行创建/修改人工覆盖文件
    if hook_event == "PreToolUse" and rel_low == ".scopeguard_override":
        return emit_pre_deny(
            "ScopeGuard 门禁拦截：.scopeguard_override 为人工显式覆盖标记，必须由用户本人手动创建或通过环境变量 SCOPEGUARD_OVERRIDE_REASON 触发，禁止 Agent 代写。"
        )

    # 2. PreToolUse：仅拦两个关键 PM 拐点
    if hook_event == "PreToolUse":
        if rel_low.startswith("deliverables/"):
            rc, data = run_gate(sg_dir, "all")
            if rc != 0:
                reasons = join_blocks(data.get("blocks"))
                return emit_pre_deny(
                    f"ScopeGuard 门禁拦截（正式交付前尚有缺项）：{reasons}。请先补齐后再写入交付物；如需人工覆盖，请由用户设置环境变量 SCOPEGUARD_OVERRIDE_REASON 或手动创建 .scopeguard/.scopeguard_override。"
                )
            return 0

        if is_finalizing_state(rel_low, incoming):
            rc, data = run_gate(sg_dir, "finalize")
            if rc != 0:
                reasons = join_blocks(data.get("blocks"))
                return emit_pre_deny(
                    f"ScopeGuard 定稿门禁拦截（拐点 ②）：{reasons}。请补齐三层验收口径、R3 人工基线或只读评审记录，或由用户显式覆盖。"
                )
            return 0

        if rel_low in ("方案.md", "plan.md") and re.search(r"(##\s*7\.\s*Agent|工具与权限|编排与循环)", incoming):
            triage_file = os.path.join(sg_dir, "triage.md")
            if os.path.isfile(triage_file):
                rc, data = run_gate(sg_dir, "plan")
                if rc != 0 and any("终止门禁" in b for b in (data.get("blocks") or [])):
                    reasons = join_blocks(data.get("blocks"))
                    return emit_pre_deny(
                        f"ScopeGuard 终止门禁拦截（拐点 ①）：{reasons}。如需人工覆盖，请由用户显式设置 SCOPEGUARD_OVERRIDE_REASON。"
                    )
        return 0

    # 3. PostToolUse：编辑方案或评测集后仅做软检查提示（不阻断）
    if hook_event == "PostToolUse":
        if rel_low in ("方案.md", "plan.md") or rel_low.startswith("evals/"):
            _, data = run_gate(sg_dir, "all")
            blocks = data.get("blocks") or []
            warns = data.get("warns") or []
            if blocks or warns:
                items = [f"待补项：{b.rstrip('。')}" for b in blocks[:4]] + [f"提示：{w.rstrip('。')}" for w in warns[:2]]
                return emit_post_hint("[ScopeGuard 软检查提示，未阻断] " + " | ".join(items))
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
