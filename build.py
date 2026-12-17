#!/usr/bin/env python3
"""Generate editor-specific adapters from core/task-grading.md.

Run: python -I build.py
The generated files are committed; edit core/task-grading.md, not adapters/.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent
CORE = (ROOT / "core" / "task-grading.md").read_text(encoding="utf-8").strip()
START = "<!-- task-grading:start -->"
END = "<!-- task-grading:end -->"

CURSOR_FM = """---
description: 任务分级与执行路由（T1-T4）：先判级再动手，T4 直答、T3 直接做、T2/T1 走流程
alwaysApply: true
---
"""

COPILOT_FM = """---
applyTo: "**"
---
"""

DEVIN_FM = """---
trigger: always_on
---
"""

CONTINUE_FM = """---
name: task-grading
description: 任务分级与执行路由（T1-T4）：先判级再动手，T4 直答、T3 直接做、T2/T1 走流程
alwaysApply: true
---
"""

KIRO_FM = """---
inclusion: always
name: task-grading
description: 任务分级与执行路由（T1-T4）：先判级再动手，T4 直答、T3 直接做、T2/T1 走流程
---
"""

# (relative output path, frontmatter, mode)
# mode "plain": frontmatter + core, standalone file
# mode "block": marked block, safe to append to an existing file
ADAPTERS = [
    ("adapters/AGENTS.md", "", "block"),
    ("adapters/cursor/task-grading.mdc", CURSOR_FM, "plain"),
    ("adapters/copilot/task-grading.instructions.md", COPILOT_FM, "plain"),
    ("adapters/cline/task-grading.md", "", "plain"),
    ("adapters/roo/task-grading.md", "", "plain"),
    ("adapters/devin/task-grading.md", DEVIN_FM, "plain"),
    ("adapters/windsurf/task-grading.md", DEVIN_FM, "plain"),
    ("adapters/continue/task-grading.md", CONTINUE_FM, "plain"),
    ("adapters/kiro/task-grading.md", KIRO_FM, "plain"),
    ("adapters/trae/task-grading.md", "", "plain"),
    ("adapters/zed/task-grading.rules", "", "block"),
    ("adapters/aider/CONVENTIONS.md", "", "block"),
    ("adapters/gemini/GEMINI.md", "", "block"),
    ("adapters/universal/PROMPT.md", "", "prompt"),
]

# Skill package version; bump both lines together when cutting a release.
VERSION = "0.0.1"
RELEASE_DATE = "2026-12-17"

SKILL_FM = f"""---
name: task-grading
description: 任务分级与执行路由（T1-T4 / task grading）。用于任何需要判断“这事该做多重”的请求：按范围/复杂度/风险/意图定级，T4 直接回答、T3 直接做并自检、T2 走 4 步、T1 走 6 步；含审查级别、汇报模板、动态升降级与用户覆盖。用户说“判一下级别 / 这是 T 几 / 走完整流程 / 不用走流程直接做 / 快速处理 / 认真做 / 简单问题别搞复杂”时使用。
when_to_use: 开始任何开发、修复、重构、配置、调研任务之前；或用户对流程轻重有异议、要求加速或减速时。纯闲聊与纯事实问答不必加载。
metadata:
  version: "{VERSION}"
---
"""

SKILL_TAIL = f"""
## 9. 详细流程

**T1 / T2 执行前**读 `references/workflows.md`，内含：6 步 / 4 步 / 2 步流程、审查 L1–L3、汇报模板、用户控制、跨编辑器能力映射。
**T3 / T4 不需要**读该文件。

> 本技能不绑定编辑器：只定义判级、意图与降级规则，具体工具用当前编辑器提供的能力。
> 与工作区 AGENTS.md / CLAUDE.md 冲突时，以工作区规则为准。

*版本：v{VERSION} · {RELEASE_DATE} · 源：通用协作规则 AGENTS.md v3.2「三、任务分级系统」*
"""


def render(frontmatter: str, mode: str) -> str:
    if mode == "block":
        return f"{START}\n{CORE}\n{END}\n"
    if mode == "prompt":
        return (
            "# 任务分级规则（粘贴到任意 AI 编辑器 / 聊天）\n\n"
            "把下面这段作为本次会话的工作规则；它低于项目已有规则的优先级。\n\n"
            f"{START}\n{CORE}\n{END}\n"
        )
    return frontmatter + "\n" + CORE + "\n"


def main() -> None:
    for rel, frontmatter, mode in ADAPTERS:
        out = ROOT / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render(frontmatter, mode), encoding="utf-8", newline="\n")
        print(f"wrote {rel}")

    skill_out = ROOT / "task-grading" / "SKILL.md"
    skill_out.parent.mkdir(parents=True, exist_ok=True)
    skill_out.write_text(SKILL_FM + "\n" + CORE + "\n" + SKILL_TAIL, encoding="utf-8", newline="\n")
    print("wrote task-grading/SKILL.md")


if __name__ == "__main__":
    main()
