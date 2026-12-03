# task_grading

**简体中文** | [English](README.en.md)

跨编辑器的任务分级规则：让 AI 先判断任务该做多重（T1–T4），再决定走多重的流程。T4 直接答，T3 直接做，T1/T2 才走完整流程。

> Portable T1–T4 task-grading rules for AI coding agents. A single `AGENTS.md` covers most editors; native `SKILL.md` for ZCode / Claude Code / Codex.

![levels](https://img.shields.io/badge/levels-T1%E2%80%93T4-blue)
![editors](https://img.shields.io/badge/editors-15-green)
![license](https://img.shields.io/badge/license-MIT-lightgrey)

## 三种做法对照

| 维度 | 无分级规则 | 一律走完整流程 | T1–T4 分级 |
|------|-----------|---------------|-----------|
| 简单问答 | 直接答，但复杂任务也容易直接开干 | 也走 6 步，慢且啰嗦 | **T4 直答** |
| 复杂任务 | 容易漏需求、返工 | 覆盖完整，但成本固定偏高 | **T1/T2 按需走流程** |
| 流程开销 | 低（返工成本另算） | 高，且与任务难度无关 | **随任务级别伸缩** |
| 审查覆盖 | 靠运气 | 每个任务都审查 | **T1/T2 强制独立审查，T3 自检** |
| 用户打扰 | 少 | 多（方案、进度、报告） | **只在 T1/T2 阶段汇报** |
| 可预测性 | 低 | 高但僵硬 | **高，且支持动态升降级** |

一句话：**不是把流程砍掉，而是把流程放到该放的地方。**

## 使用 skill vs 不使用 skill

同一句请求，装不装规则，差别不在模型能力，而在流程是否可预测。

| 维度 | 不使用 skill | 使用 T1–T4 skill |
|------|-------------|------------------|
| 判级依据 | 模型按上下文即兴判断 | 范围 / 复杂度 / 风险 / 意图，四维判级 |
| 简单问题 | 可能直接答，也可能过度规划 | **T4 固定直答**，不建清单、不派子智能体 |
| 复杂任务 | 可能直接开干，或只做浅层计划 | **T1/T2 强制需求理解、方案对比、验收标准** |
| 审查 | 通常没有独立审查 | **执行者 ≠ 审查者**，按 L1–L3 审查 |
| 汇报 | 节奏不固定，取决于模型 | T4 不汇报、T3 一句话、T2/T1 阶段汇报 |
| 用户控制 | 只能反复用自然语言纠正 | “直接做 / 走完整流程”可显式加速或减速 |
| 跨编辑器 | 每个编辑器、每个会话行为不同 | 同一套规则接入 15 种编辑器 |
| 额外成本 | 无 | 一份常驻规则 + 按级别伸缩的流程开销 |

**它不改变什么：** 不提升模型本身能力，不保证结果一定正确；它改变的是“任务走多重流程、谁来审查、何时汇报”。

**什么时候不必装：** 纯聊天、一次性事实问答、对延迟极敏感且可逆的小任务；这些场景 T4 本来就该直答。

```mermaid
flowchart LR
    subgraph WITHOUT["不使用 skill"]
        W1["同一句请求"] --> W2["模型按默认习惯处理"]
        W2 --> W3["流程与结果随模型 / 编辑器 / 上下文波动"]
    end
    subgraph WITH["使用 T1–T4 skill"]
        S1["同一句请求"] --> S2["四维判级"]
        S2 --> S3["T4 / T3 / T2 / T1"]
        S3 --> S4["匹配的流程 + 独立审查"]
        S4 --> S5["可预测的交付与汇报"]
    end
```

## 一张图看懂判级

```mermaid
flowchart TD
    Q["用户请求"] --> R{"要改文件吗？"}
    R -->|否| S{"需要跨多文件调查？"}
    S -->|否| T4["T4 即时<br/>直接回答"]
    S -->|是| T3R["T3 快速<br/>只读调查"]
    R -->|是| C{"范围与风险"}
    C -->|单点、可逆| T3W["T3 快速<br/>2 步 + 自检"]
    C -->|2–3 文件 / 根因未知| T2["T2 标准<br/>4 步 + L2 审查"]
    C -->|跨模块 / 架构 / 高风险| T1["T1 完整<br/>6 步 + L2–L3 审查"]
    T1 --> X{"生产写 / 删除 / 外发？"}
    T2 --> X
    X -->|是| STOP["暂停并取得明确确认"]
    X -->|否| GO["执行"]
```

### 判级示例

| 用户请求 | 判级 | 处理方式 |
|---------|------|---------|
| “这个函数是干嘛的？” | T4 | 直接回答 |
| “把 README 里的端口改成 8080” | T3 | 改完一句话 |
| “登录接口偶发 500，查一下” | T2 | 4 步 + L2 审查 |
| “加一套 RBAC 权限体系” | T1 | 6 步 + L2–L3 审查 |
| “生产环境把这批脏数据清掉” | T1 + 人工确认 | 不可逆 + 生产写操作 |

## 分级取舍：成本 vs 保障

```mermaid
quadrantChart
    title 流程成本与保障强度
    x-axis 低流程成本 --> 高流程成本
    y-axis 低保障 --> 高保障
    quadrant-1 重流程区
    quadrant-2 理想区
    quadrant-3 轻流程区
    quadrant-4 过度流程区
    T4 即时: [0.12, 0.15]
    T3 快速: [0.32, 0.38]
    T2 标准: [0.62, 0.72]
    T1 完整: [0.88, 0.92]
```

T4 追求零流程成本；T3 用最小流程换可逆；T2/T1 把成本花在需求、审查和验收上。

## 同一句提问，两种处理

```mermaid
sequenceDiagram
    autonumber
    participant U as 用户
    participant N as 无分级 AI
    participant G as T1–T4 AI
    U->>N: 这个函数是干嘛的？
    N->>N: 建清单、派子智能体、写方案
    N-->>U: 长报告 + 流程说明
    U->>G: 这个函数是干嘛的？
    G-->>U: 直接回答（T4）
```

## 各级流程长度

```mermaid
timeline
    title T1 六步流程（不允许跳步）
    Step 1 : 需求理解 : 产出验收标准
    Step 2 : 方案对决 : 用户选择
    Step 3 : 技术方案 : 任务清单
    Step 4 : 编码执行 : 独立审查
    Step 5 : 测试验收 : 验收结论
    Step 6 : 完成报告 : 汇总交付
```

| 级别 | 适用场景 | 流程 | 子智能体 | 审查 | 汇报 |
|------|---------|------|---------|------|------|
| **T1-完整** | 新功能、重构、架构变更、跨模块改造 | 6 步 | 多个 | L2–L3 | 每步完整 |
| **T2-标准** | 功能优化、中等 Bug、接口、多文件修改 | 4 步 | 2–3 个 | L2 | 阶段 + 下一步 |
| **T3-快速** | 小 Bug、配置、文档、单文件小改、只读调查 | 2 步 | 0–1 个 | 自检 | 一句话 |
| **T4-即时** | 信息查询、简单问答、看日志/状态 | 直接回答 | 无 | 无 | 不汇报 |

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
| `all` | 下表中除“任意聊天工具”外的全部 14 种 |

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

```mermaid
pie showData
    title 15 种接入方式（含通用兜底）
    "原生技能 SKILL.md" : 3
    "编辑器规则文件" : 11
    "AGENTS.md / 通用提示词" : 1
```

**格式核对日期：2026-12-03。** Claude Code、Codex、Cline、Copilot、Windsurf/Devin、Continue、Kiro 按官方文档核对；Cursor 官方文档当前不可达（域名迁移），按长期稳定的 `.cursor/rules/*.mdc` 约定提供，并由 `AGENTS.md` 兜底；Roo、Trae、Zed、Aider、Gemini 按公开约定提供。规则格式会随版本变化，未列出的编辑器优先用 `AGENTS.md` 或通用 `PROMPT.md`。

## 怎么触发

- **自然语言**：说“判一下级别 / 这是 T 几 / 走完整流程 / 不用走流程直接做 / 快速处理 / 认真做 / 简单问题别搞复杂”。
- **英文触发**：说 “grade this / how heavy should this be / go full process / just do it / keep it simple”。
- **自动**：技能原生编辑器靠 `description` / `when_to_use` 匹配；规则适配器（`always_on` / `alwaysApply` / `inclusion: always`）每次会话都会加载。
- **可选：全局路由行**。想让技能原生编辑器每个会话都主动加载，在全局指令文件的核心原则里加一行：

  > 任务分级 T1-T4：按任务范围/复杂度/风险/用户意图判断级别，简单问题直接回答，不走过场；判级是内部动作，T4/T3 不播报，T1/T2 仅开头一行说明。判级细则、各等级工作流与汇报模板见 `task-grading` 技能（T1/T2 或需要完整流程时加载）；工作区规则已定义时以工作区规则为准

  对应文件：ZCode `~/.zcode/AGENTS.md`、Claude Code `~/.claude/CLAUDE.md`、Codex `~/.codex/AGENTS.md`。

## 目录结构

```text
task_grading/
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

> 仓库目录名是 `task_grading`；技能名与安装路径仍保持 `task-grading`，避免破坏已有安装。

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

## License

[MIT](LICENSE)

---

[English](README.en.md) | **简体中文**
