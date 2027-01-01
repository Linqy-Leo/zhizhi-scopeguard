#!/usr/bin/env python3
"""Claude Code 轻量分层门禁 Hook 适配脚本（纯 Python 标准库）。

定位说明：本脚本是低摩擦的工作流护栏（覆盖 Write/Edit/MultiEdit 及常见 Bash 写命令），
并非操作系统级安全沙箱；若 Agent 拥有无限制终端权限，强安全隔离仍依赖宿主机权限边界。

行为边界：
1. 非 `.scopeguard/` 目录下的常规编辑、草稿与命令：零阻断、零输出；
2. 拦截 Agent 通过文件工具或常见 Bash 写命令创建/改写 `.scopeguard/.scopeguard_override`；
3. `PostToolUse`：编辑 `.scopeguard/evals/` 或 `.scopeguard/方案.md` 后仅输出软检查提示（不阻断）；
4. `PreToolUse`：仅在 PM 两拐点拦截（用户可通过环境变量或手动创建 `.scopeguard_override` 覆盖）：
   - 拐点 ①：向 `.scopeguard/deliverables/` 写入正式交付物，或已有全 R0/R1 判定却强写 Agent 设计；
   - 拐点 ②：将 `.scopeguard/state.json` / `status.md` 标为定稿/实现，或向 `deliverables/` 写入交付物时未过定稿校验。

退出码（遵循 Claude Code Hook 协议）：0 = 放行；2 = 阻断并反馈原因。
"""
import json
import os
import re
import subprocess
import sys

if not sys.stdout.isatty() and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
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
    payload = {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "message": reason,
        }
    }
    print(json.dumps(payload, ensure_ascii=False))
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
            "ScopeGuard 工作流护栏拦截：禁止通过终端命令代写 .scopeguard_override，人工覆盖必须由用户本人创建或设置环境变量 SCOPEGUARD_OVERRIDE_REASON。"
        )
    sg_dir = locate_scopeguard_from_cmd(cmd, cwd)
    if re.search(r"\.scopeguard[\\/]+deliverables", cmd, re.I):
        rc, data = run_gate(sg_dir, "all")
        if rc != 0:
            reasons = "；".join(data.get("blocks") or [])
            return emit_pre_deny(
                f"ScopeGuard 门禁拦截（禁止绕过写入正式交付物）：{reasons}。如需人工覆盖，请由用户设置 SCOPEGUARD_OVERRIDE_REASON。"
            )
    if re.search(r"\.scopeguard[\\/]+(state\.json|status\.md)", cmd, re.I) and re.search(
        r"(finalized|定稿|实现|交付)", cmd, re.I
    ):
        rc, data = run_gate(sg_dir, "finalize")
        if rc != 0:
            reasons = "；".join(data.get("blocks") or [])
            return emit_pre_deny(
                f"ScopeGuard 定稿门禁拦截（拐点 ②）：{reasons}。请补齐三层验收与评审记录，或由用户显式覆盖。"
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

    if hook_event == "PreToolUse" and tool_name == "Bash":
        return handle_bash_pre(str(tool_input.get("command") or ""), cwd)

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
            "ScopeGuard 工作流护栏拦截：.scopeguard_override 为人工显式覆盖标记，必须由用户本人手动创建或通过环境变量 SCOPEGUARD_OVERRIDE_REASON 触发，禁止 Agent 代写。"
        )

    # 2. PreToolUse：仅拦两个关键 PM 拐点
    if hook_event == "PreToolUse":
        if rel_low.startswith("deliverables/"):
            rc, data = run_gate(sg_dir, "all")
            if rc != 0:
                reasons = "；".join(data.get("blocks") or [])
                return emit_pre_deny(
                    f"ScopeGuard 门禁拦截（正式交付前未达标）：{reasons}。如需人工覆盖，请由用户设置环境变量 SCOPEGUARD_OVERRIDE_REASON 或手动创建 .scopeguard/.scopeguard_override。"
                )
            return 0

        if is_finalizing_state(rel_low, incoming):
            rc, data = run_gate(sg_dir, "finalize")
            if rc != 0:
                reasons = "；".join(data.get("blocks") or [])
                return emit_pre_deny(
                    f"ScopeGuard 定稿门禁拦截（拐点 ②）：{reasons}。请补齐三层验收口径、R3 人工基线或只读评审记录，或由用户显式覆盖。"
                )
            return 0

        if rel_low in ("方案.md", "plan.md") and re.search(r"(##\s*7\.\s*Agent|工具与权限|编排与循环)", incoming):
            triage_file = os.path.join(sg_dir, "triage.md")
            if os.path.isfile(triage_file):
                rc, data = run_gate(sg_dir, "plan")
                if rc != 0 and any("终止门禁" in b for b in (data.get("blocks") or [])):
                    reasons = "；".join(data.get("blocks") or [])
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
                items = [f"待补项：{b}" for b in blocks[:4]] + [f"提示：{w}" for w in warns[:2]]
                return emit_post_hint("[ScopeGuard 软检查提示，未阻断] " + " | ".join(items))
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
