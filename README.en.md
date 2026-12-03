# task_grading

[简体中文](README.md) | **English**

Portable, editor-agnostic task-grading rules for AI coding agents: decide how heavy a task should be (T1–T4) before choosing a workflow. T4 answers directly, T3 executes directly, and only T1/T2 run the full process.

> 跨编辑器的任务分级规则：让 AI 先判断任务该做多重（T1–T4），再决定走多重的流程。T4 直接答，T3 直接做，T1/T2 才走完整流程。

![levels](https://img.shields.io/badge/levels-T1%E2%80%93T4-blue)
![editors](https://img.shields.io/badge/editors-15-green)
![license](https://img.shields.io/badge/license-MIT-lightgrey)

## Three approaches compared

| Dimension | No grading | Always full workflow | T1–T4 grading |
|-----------|------------|----------------------|---------------|
| Simple question | Answers directly, but complex tasks also get rushed | Runs all 6 steps — slow and verbose | **T4 answers directly** |
| Complex task | Missed requirements, rework | Well covered, but fixed high cost | **T1/T2 run the workflow they need** |
| Process overhead | Low (rework cost not counted) | High, regardless of task difficulty | **Scales with task level** |
| Review coverage | Luck | Every task reviewed | **T1/T2 require independent review; T3 self-checks** |
| User interruption | Low | High (options, progress, reports) | **Reports only during T1/T2** |
| Predictability | Low | High but rigid | **High, with dynamic upgrade/downgrade** |

In one sentence: **don't remove the process — put it where it belongs.**

## Using the skill vs. not using it

With the same request, the difference is not model capability — it's whether the process is predictable.

| Dimension | Without the skill | With the T1–T4 skill |
|-----------|-------------------|----------------------|
| Grading basis | The model judges ad hoc from context | Scope / complexity / risk / intent — four dimensions |
| Simple question | May answer directly, or over-plan | **T4 always answers directly** — no task list, no subagents |
| Complex task | May start coding, or only do a shallow plan | **T1/T2 require requirement review, option comparison, acceptance criteria** |
| Review | Usually no independent review | **Executor ≠ reviewer**, L1–L3 review |
| Reporting | Unpredictable rhythm | T4 silent, T3 one line, T2/T1 stage reports |
| User control | Repeated natural-language corrections | "Just do it / go full process" explicitly speeds up or slows down |
| Cross-editor | Behavior differs per editor and session | One rule set, 15 integration targets |
| Extra cost | None | One always-on rule file + workflow cost that scales with level |

**What it does not change:** it does not make the model smarter or guarantee correctness; it changes how much process a task gets, who reviews it, and when to report.

**When you don't need it:** pure chat, one-off factual Q&A, and latency-sensitive reversible tasks — T4 should answer directly anyway.

```mermaid
flowchart LR
    subgraph WITHOUT["Without the skill"]
        W1["Same request"] --> W2["Model follows its default habits"]
        W2 --> W3["Process and outcome vary by model / editor / context"]
    end
    subgraph WITH["With the T1–T4 skill"]
        S1["Same request"] --> S2["Four-dimension grading"]
        S2 --> S3["T4 / T3 / T2 / T1"]
        S3 --> S4["Matched workflow + independent review"]
        S4 --> S5["Predictable delivery and reporting"]
    end
```

## Grading at a glance

```mermaid
flowchart TD
    Q["User request"] --> R{"Will it change files?"}
    R -->|No| S{"Multi-file investigation?"}
    S -->|No| T4["T4 Instant<br/>Answer directly"]
    S -->|Yes| T3R["T3 Quick<br/>Read-only investigation"]
    R -->|Yes| C{"Scope and risk"}
    C -->|Single point, reversible| T3W["T3 Quick<br/>2 steps + self-check"]
    C -->|2–3 files / unknown root cause| T2["T2 Standard<br/>4 steps + L2 review"]
    C -->|Cross-module / architecture / high risk| T1["T1 Full<br/>6 steps + L2–L3 review"]
    T1 --> X{"Production write / delete / external send?"}
    T2 --> X
    X -->|Yes| STOP["Pause and get explicit confirmation"]
    X -->|No| GO["Execute"]
```

### Grading examples

| User request | Level | Handling |
|--------------|-------|----------|
| "What does this function do?" | T4 | Answer directly |
| "Change the port in README to 8080" | T3 | Change it, one-line report |
| "The login endpoint intermittently returns 500 — investigate" | T2 | 4 steps + L2 review |
| "Add a full RBAC permission system" | T1 | 6 steps + L2–L3 review |
| "Delete this batch of dirty data in production" | T1 + human confirmation | Irreversible + production write |

## The trade-off: cost vs. assurance

```mermaid
quadrantChart
    title Process cost vs. assurance
    x-axis Low process cost --> High process cost
    y-axis Low assurance --> High assurance
    quadrant-1 Heavy process
    quadrant-2 Sweet spot
    quadrant-3 Light process
    quadrant-4 Over-processing
    T4 Instant: [0.12, 0.15]
    T3 Quick: [0.32, 0.38]
    T2 Standard: [0.62, 0.72]
    T1 Full: [0.88, 0.92]
```

T4 aims for zero process cost. T3 spends the minimum needed for reversibility. T2/T1 spend it on requirements, review, and acceptance.

## One question, two behaviors

```mermaid
sequenceDiagram
    autonumber
    participant U as User
    participant N as Ungraded AI
    participant G as T1–T4 AI
    U->>N: What does this function do?
    N->>N: Build a plan, spawn subagents, draft options
    N-->>U: Long report + process narration
    U->>G: What does this function do?
    G-->>U: Direct answer (T4)
```

## Workflow length by level

```mermaid
timeline
    title T1 — six steps (no skipping)
    Step 1 : Requirement review : Acceptance criteria
    Step 2 : Option comparison : User chooses
    Step 3 : Technical plan : Task list
    Step 4 : Implementation : Independent review
    Step 5 : Testing and acceptance : Acceptance result
    Step 6 : Final report : Summary and handoff
```

| Level | Typical scope | Workflow | Subagents | Review | Reporting |
|-------|---------------|----------|-----------|--------|-----------|
| **T1 — Full** | New features, refactors, architecture changes, cross-module work | 6 steps | Multiple | L2–L3 | Full report per step |
| **T2 — Standard** | Feature optimization, medium bugs, APIs, multi-file edits | 4 steps | 2–3 | L2 | Stage + next step |
| **T3 — Quick** | Small bugs, config, docs, single-file edits, read-only investigation | 2 steps | 0–1 | Self-check | One line |
| **T4 — Instant** | Information lookup, simple Q&A, logs/status | Answer directly | None | None | No report |

## What it fixes

| Failure mode | Cost | How these rules help |
|--------------|------|----------------------|
| Full workflow for simple questions | Slow, verbose | T4 answers directly; T3 just does it — no ceremony |
| Complex tasks started without a plan | Missed requirements, rework, risk | T1/T2 require the workflow + independent review |
| Grading narration floods the chat | Distracts the user | Grading stays internal; T4/T3 never announce it |

## Quick start

### Option A: one file (widest editor coverage)

Append the contents of `adapters/AGENTS.md` to your project's `AGENTS.md` (create it if missing).

Covers Codex, Cursor, Cline, GitHub Copilot, Windsurf/Devin, Zed, and other editors that read a project-root `AGENTS.md`.

### Option B: one-command installer (recommended)

Windows:

```powershell
.\install.ps1 -Target <your-project> -Editors recommended
```

macOS / Linux:

```bash
./install.sh --target <your-project> --editors recommended
```

| Preset | Project-level install |
|--------|----------------------|
| `minimal` | `AGENTS.md` |
| `recommended` (default) | `AGENTS.md` + Cursor + GitHub Copilot + Claude Code |
| `all` | All 14 editor targets below (excluding the chat fallback) |

You can also pick editors explicitly: `-Editors agents,cursor,copilot` or `--editors agents,cursor,copilot`.
Preview the files first with `-DryRun` / `--dry-run`.

### Option C: native skill (ZCode / Claude Code / Codex)

Copy the whole `task-grading/` directory to the matching location:

| Editor | User level | Project level |
|--------|------------|---------------|
| ZCode | `~/.zcode/skills/task-grading/` | — |
| Claude Code | `~/.claude/skills/task-grading/` | `.claude/skills/task-grading/` |
| Codex | `~/.codex/skills/task-grading/` | project-root `AGENTS.md` |

On Windows:

```powershell
.\install.ps1 -Scope user -Editors recommended
```

## Support matrix

| Editor | Install path | Format | Mechanism |
|--------|--------------|--------|-----------|
| **ZCode** | `~/.zcode/skills/task-grading/` | `SKILL.md` | Skill |
| **Claude Code** | `.claude/skills/task-grading/` or `~/.claude/skills/` | `SKILL.md` | Skill |
| **Codex** | `~/.codex/skills/task-grading/` | `SKILL.md` | Skill / `AGENTS.md` |
| **Cursor** | `.cursor/rules/task-grading.mdc` | MDC + `alwaysApply: true` | Rule |
| **GitHub Copilot** | `.github/instructions/task-grading.instructions.md` | `applyTo: "**"` | Rule |
| **Cline** | `.clinerules/task-grading.md` (or `.cline/rules/`) | Markdown | Rule |
| **Roo Code** | `.roo/rules/task-grading.md` | Markdown | Rule |
| **Windsurf / Devin** | `.devin/rules/task-grading.md` (legacy `.windsurf/rules/`) | `trigger: always_on` | Rule |
| **Continue** | `.continue/rules/task-grading.md` | `alwaysApply: true` | Rule |
| **Kiro** | `.kiro/steering/task-grading.md` | `inclusion: always` | Rule |
| **Trae** | `.trae/rules/task-grading.md` | Markdown | Rule |
| **Zed** | `.rules` or `AGENTS.md` | Markdown | Rule |
| **Aider** | `CONVENTIONS.md` | Markdown | Rule |
| **Gemini CLI** | `GEMINI.md` or `~/.gemini/GEMINI.md` | Markdown | Rule |
| **Any chat tool** | Paste `adapters/universal/PROMPT.md` | Plain text | Fallback |

```mermaid
pie showData
    title 15 integration targets (including the universal fallback)
    "Native skill (SKILL.md)" : 3
    "Editor rule file" : 11
    "AGENTS.md / universal prompt" : 1
```

**Formats verified 2026-12-03.** Claude Code, Codex, Cline, Copilot, Windsurf/Devin, Continue, and Kiro were checked against official documentation. Cursor's docs were unreachable at the time (domain migration), so the long-stable `.cursor/rules/*.mdc` convention is provided, with `AGENTS.md` as a fallback. Roo, Trae, Zed, Aider, and Gemini follow their public conventions. Rule formats change between versions; for any editor not listed, prefer `AGENTS.md` or the universal `PROMPT.md`.

## How to trigger it

- **Natural language (Chinese)**: “判一下级别 / 这是 T 几 / 走完整流程 / 不用走流程直接做 / 快速处理 / 认真做 / 简单问题别搞复杂”.
- **Natural language (English)**: “grade this / how heavy should this be / go full process / just do it / keep it simple”.
- **Automatic**: skill-native editors match on `description` / `when_to_use`; rule adapters (`always_on` / `alwaysApply` / `inclusion: always`) load every session.
- **Optional global routing line.** To make skill-native editors load the skill proactively every session, add this line to the core principles in your global instruction file:

  > 任务分级 T1-T4：按任务范围/复杂度/风险/用户意图判断级别，简单问题直接回答，不走过场；判级是内部动作，T4/T3 不播报，T1/T2 仅开头一行说明。判级细则、各等级工作流与汇报模板见 `task-grading` 技能（T1/T2 或需要完整流程时加载）；工作区规则已定义时以工作区规则为准

  Corresponding files: ZCode `~/.zcode/AGENTS.md`, Claude Code `~/.claude/CLAUDE.md`, Codex `~/.codex/AGENTS.md`.

## Repository layout

```text
task_grading/
├── core/task-grading.md        # Single source of truth (compact, always-on rules)
├── task-grading/               # Native skill build
│   ├── SKILL.md                # Generated by build.py; do not edit
│   └── references/workflows.md # Full workflows, review, reporting templates
├── adapters/                   # Editor adapters (generated by build.py)
│   ├── AGENTS.md
│   ├── cursor/task-grading.mdc
│   ├── copilot/task-grading.instructions.md
│   ├── cline/task-grading.md
│   ├── roo/task-grading.md
│   ├── devin/task-grading.md
│   ├── windsurf/task-grading.md
│   ├── continue/task-grading.md
│   ├── kiro/task-grading.md
│   ├── trae/task-grading.md
│   ├── zed/task-grading.rules
│   ├── aider/CONVENTIONS.md
│   ├── gemini/GEMINI.md
│   └── universal/PROMPT.md
├── build.py                    # Regenerates SKILL.md and adapters from core
├── install.ps1                 # Windows installer
├── install.sh                  # macOS / Linux installer
└── sync.ps1                    # Maintainer helper: sync to four local skill roots
```

> The repository directory is `task_grading`; the skill name and install paths remain `task-grading` for backward compatibility.

## Updating

1. Edit `core/task-grading.md` (the only source of grading logic).
2. Regenerate:

   ```bash
   python -I build.py
   ```

3. Re-run the installer (or overwrite the target files manually).

`task-grading/SKILL.md` and everything under `adapters/` are generated. Do not edit them directly — the next build will overwrite your changes.

## Uninstall

- Skill directories: delete the corresponding `task-grading/` directory.
- Standalone rule files: delete the file (for example `.cursor/rules/task-grading.mdc`).
- Append-style files (`AGENTS.md`, `.rules`, `CONVENTIONS.md`, `GEMINI.md`): delete the whole block between `<!-- task-grading:start -->` and `<!-- task-grading:end -->`.

## Known limitations

- These rules assume the editor can read/write files and run commands. Plain chat tools only get “grading + advice”, not automatic execution.
- Subagent count and parallelism vary by editor. The rules already specify a single-threaded fallback and forbid inventing tools.
- Rule file formats can change between editor versions. The installer only places files; it cannot guarantee that older editor versions recognize newer paths.

## License

[MIT](LICENSE)

---

**English** | [简体中文](README.md)
