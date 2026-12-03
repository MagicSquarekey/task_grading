# task-grading

跨编辑器的任务分级规则：让 AI 先判断任务该做多重（T1–T4），再决定走多重的流程。T4 直接答，T3 直接做，T1/T2 才走完整流程。

> Portable T1–T4 task-grading rules for AI coding agents. A single `AGENTS.md` covers most editors; native `SKILL.md` for ZCode / Claude Code / Codex.

## 解决什么

| 错误 | 后果 | 这套规则 |
|------|------|---------|
| 简单问题也走完整流程 | 慢、啰嗦 | T4 直答、T3 直接做，不摆流程 |
| 复杂任务直接开干 | 漏需求、返工、风险 | T1/T2 强制走流程 + 独立审查 |
| 判级过程刷屏 | 打扰用户 | 判级是内部动作，T4/T3 不播报 |

## 30 秒开始

### 方案 A：只装一个文件（覆盖最多编辑器）

把 `adapters/AGENTS.md` 的内容追加到项目的 `AGENTS.md`（没有就新建）。

覆盖：Codex、Cursor、Cline、GitHub Copilot、Windsurf/Devin、Zed 等——这些编辑器都会读项目根的 `AGENTS.md`。

### 方案 B：一键安装（推荐）

Windows：

```powershell
.\install.ps1 -Target <你的项目目录> -Editors recommended
```

macOS / Linux：

```bash
./install.sh --target <你的项目目录> --editors recommended
```

| 预设 | 项目级安装内容 |
|------|---------------|
| `minimal` | `AGENTS.md` |
| `recommended`（默认） | `AGENTS.md` + Cursor + GitHub Copilot + Claude Code |
| `all` | 下表中的全部 14 种 |

也可以指定编辑器：`-Editors agents,cursor,copilot` 或 `--editors agents,cursor,copilot`。
先看会写哪些文件：加 `-DryRun` / `--dry-run`。

### 方案 C：技能原生（ZCode / Claude Code / Codex）

把整个 `task-grading/` 目录复制到对应位置：

| 编辑器 | 用户级 | 项目级 |
|--------|--------|--------|
| ZCode | `~/.zcode/skills/task-grading/` | — |
| Claude Code | `~/.claude/skills/task-grading/` | `.claude/skills/task-grading/` |
| Codex | `~/.codex/skills/task-grading/` | 用项目根 `AGENTS.md` |

Windows 可以用：

```powershell
.\install.ps1 -Scope user -Editors recommended
```

## 支持矩阵

| 编辑器 | 安装路径 | 格式 | 方式 |
|--------|---------|------|------|
| **ZCode** | `~/.zcode/skills/task-grading/` | `SKILL.md` | 技能 |
| **Claude Code** | `.claude/skills/task-grading/` 或 `~/.claude/skills/` | `SKILL.md` | 技能 |
| **Codex** | `~/.codex/skills/task-grading/` | `SKILL.md` | 技能 / `AGENTS.md` |
| **Cursor** | `.cursor/rules/task-grading.mdc` | MDC + `alwaysApply: true` | 规则 |
| **GitHub Copilot** | `.github/instructions/task-grading.instructions.md` | `applyTo: "**"` | 规则 |
| **Cline** | `.clinerules/task-grading.md`（或 `.cline/rules/`） | Markdown | 规则 |
| **Roo Code** | `.roo/rules/task-grading.md` | Markdown | 规则 |
| **Windsurf / Devin** | `.devin/rules/task-grading.md`（旧版 `.windsurf/rules/`） | `trigger: always_on` | 规则 |
| **Continue** | `.continue/rules/task-grading.md` | `alwaysApply: true` | 规则 |
| **Kiro** | `.kiro/steering/task-grading.md` | `inclusion: always` | 规则 |
| **Trae** | `.trae/rules/task-grading.md` | Markdown | 规则 |
| **Zed** | `.rules` 或 `AGENTS.md` | Markdown | 规则 |
| **Aider** | `CONVENTIONS.md` | Markdown | 规则 |
| **Gemini CLI** | `GEMINI.md` 或 `~/.gemini/GEMINI.md` | Markdown | 规则 |
| **任意聊天工具** | 粘贴 `adapters/universal/PROMPT.md` | 纯文本 | 兜底 |

**格式核对日期：2026-12-03。** Claude Code、Codex、Cline、Copilot、Windsurf/Devin、Continue、Kiro 按官方文档核对；Cursor 官方文档当前不可达（域名迁移），按长期稳定的 `.cursor/rules/*.mdc` 约定提供，并由 `AGENTS.md` 兜底；Roo、Trae、Zed、Aider、Gemini 按公开约定提供。规则格式会随版本变化，未列出的编辑器优先用 `AGENTS.md` 或通用 `PROMPT.md`。

## 怎么触发

- **自然语言**：说“判一下级别 / 这是 T 几 / 走完整流程 / 不用走流程直接做 / 快速处理 / 认真做 / 简单问题别搞复杂”。
- **自动**：技能原生编辑器靠 `description` / `when_to_use` 匹配；规则适配器（`always_on` / `alwaysApply` / `inclusion: always`）每次会话都会加载。
- **可选：全局路由行**。想让技能原生编辑器每个会话都主动加载，在全局指令文件的核心原则里加一行：

  > 任务分级 T1-T4：按任务范围/复杂度/风险/用户意图判断级别，简单问题直接回答，不走过场；判级是内部动作，T4/T3 不播报，T1/T2 仅开头一行说明。判级细则、各等级工作流与汇报模板见 `task-grading` 技能（T1/T2 或需要完整流程时加载）；工作区规则已定义时以工作区规则为准

  对应文件：ZCode `~/.zcode/AGENTS.md`、Claude Code `~/.claude/CLAUDE.md`、Codex `~/.codex/AGENTS.md`。

## 目录结构

```text
grading_rules/
├── core/task-grading.md        # 唯一内容源（精简、常驻规则）
├── task-grading/               # 技能原生版本
│   ├── SKILL.md                # 由 build.py 生成，不要手改
│   └── references/workflows.md # 完整流程、审查、汇报模板
├── adapters/                   # 各编辑器适配文件（由 build.py 生成）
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
├── build.py                    # 从 core 重新生成 SKILL.md 和 adapters
├── install.ps1                 # Windows 安装器
├── install.sh                  # macOS / Linux 安装器
└── sync.ps1                    # 维护者自用：同步到本机四个技能根
```

## 更新

1. 改 `core/task-grading.md`（判级逻辑的唯一来源）。
2. 重新生成：

   ```bash
   python -I build.py
   ```

3. 重新运行安装器（或手动覆盖目标文件）。

`task-grading/SKILL.md` 和 `adapters/` 都是生成物，不要直接编辑，否则下次构建会被覆盖。

## 卸载

- 技能目录：删除对应的 `task-grading/` 目录。
- 独立规则文件：删除对应文件（如 `.cursor/rules/task-grading.mdc`）。
- 追加型文件（`AGENTS.md`、`.rules`、`CONVENTIONS.md`、`GEMINI.md`）：删除 `<!-- task-grading:start -->` 到 `<!-- task-grading:end -->` 之间的整段。

## 已知限制

- 这套规则假设编辑器有文件读写与命令执行能力；纯聊天工具只能获得“判级 + 建议”，不能自动执行。
- 子智能体数量、并行能力因编辑器而异；规则里已写明“能力缺失时单线程降级，禁止虚构工具”。
- 规则文件格式可能随编辑器版本变化；安装器只负责放文件，不保证旧版本编辑器能识别新路径。
