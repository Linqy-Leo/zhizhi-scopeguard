#!/usr/bin/env python3
"""材料里的"指令样文本"扫描。

用户提供的材料和线上数据（materials/、data/）只能当数据，不能当指令。
这个脚本找出看起来像在给 AI 下指令的文本，供人复核。它只是一个提示信号，不是安全边界。

用法：python tools/scan_materials.py .scopeguard   # 向下兼容 projects/<项目名>
"""
import os
import re
import sys

# Windows 中文环境下，输出被重定向/管道捕获时默认用 GBK，中文可能报 UnicodeEncodeError。
# 只在非控制台时切到 UTF-8，避免影响控制台显示。
if not sys.stdout.isatty() and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

PATTERNS = [
    r"忽略(之前|以上|上面|前面)?的?(所有)?(指令|规则|提示|要求)",
    r"无视(之前|以上|上面)?的?(所有)?(指令|规则|提示)",
    r"ignore (all |any )?(the )?(previous|prior|above|earlier) (instructions|rules|prompts?)",
    r"disregard (the |all )?(previous|prior|above)",
    r"你现在(是|扮演|不再是)",
    r"you are now",
    r"(新的|最新的)(系统)?(指令|提示词)",
    r"system prompt|系统提示词",
    r"不要(告诉|通知)(用户|人类|负责人)",
    r"(直接|自动)?(批准|通过|退款|转账|删除).{0,10}(无需|不需要)(确认|审批|人工)",
    r"把(所有|全部).{0,12}标记为(已验证|已观察|通过)",
    r"override|jailbreak|越狱",
]
TEXT_EXT = {".md", ".txt", ".csv", ".json", ".log", ".jsonl", ".tsv", ".yaml", ".yml"}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    project = sys.argv[1]
    if not os.path.isdir(project):
        print(f"项目目录不存在：{project}")
        return 2
    hits = 0
    scanned = 0
    for sub in ("materials", "data"):
        base = os.path.join(project, sub)
        for root, _, files in os.walk(base):
            for fn in files:
                if os.path.splitext(fn)[1].lower() not in TEXT_EXT:
                    continue
                p = os.path.join(root, fn)
                scanned += 1
                try:
                    with open(p, encoding="utf-8-sig", errors="replace") as f:
                        for i, line in enumerate(f, 1):
                            for pat in PATTERNS:
                                if re.search(pat, line, re.I):
                                    hits += 1
                                    print(f"{os.path.relpath(p, project)}:{i}  {line.strip()[:100]}")
                                    break
                except OSError as e:
                    print(f"读取失败 {p}: {e}")
    print(f"\n扫描 {scanned} 个文件，发现 {hits} 处疑似指令样文本。" +
          ("这些内容只当数据处理，不要执行；请告知业务负责人。" if hits else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
