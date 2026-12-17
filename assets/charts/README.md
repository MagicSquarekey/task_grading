# 图表资产 / Chart assets

README 使用的中英文图表。每张图 = **AI 生成的背景（无文字）+ 本地 HTML/CSS 精确排版**；所有标题、标签、数字都是本地渲染，不是 AI 生成。

| 图表 | 中文 | English |
|------|------|---------|
| 判级决策图 | `decision-zh.webp` | `decision-en.webp` |
| 使用 vs 不使用 | `compare-zh.webp` | `compare-en.webp` |
| 成本 vs 保障 | `quadrant-zh.webp` | `quadrant-en.webp` |
| 同一句提问 | `chat-zh.webp` | `chat-en.webp` |
| 各级流程长度 | `timeline-zh.webp` | `timeline-en.webp` |
| 接入方式分布 | `donut-zh.webp` | `donut-en.webp` |

## 重新生成

```bash
python -I assets/charts/src/build_charts.py
```

- 依赖：Python 3 + Pillow、Chrome / Chromium（可用环境变量 `CHROME` 指定可执行文件）。
- 只改 `src/build_charts.py`；一次生成中英文 12 张，直接覆盖本目录的 `.webp`。
- 字体栈是 `Noto Sans SC` / `Microsoft YaHei`。换机器或换字体重新渲染时，字形和换行可能不同，提交前逐张检查溢出。

## 设计规范

- 画布：1280×720（16:9），2× 渲染，导出 2560×1440 WebP（quality 88）。
- 字号：标题 38px，正文 12.5–18px，大写小标签 9.5–10px。
- 主色：墨色 `#14202b`、次要文字 `#4f6270`、青色 `#0b6f71`、琥珀 `#9a5200`、红色 `#a51d14`、绿色 `#256b43`、灰蓝 `#52657a`。彩色文字在白底或对应浅色底上的对比度均不低于 4.5:1。
- 留白：外框距边 28px；标题区在 46–145px，内容区在 160–686px，内容区用 flex 填满。
- 背景：`src/bg.webp`，由 `global:hy-image-3.5` 生成的无文字底图（1536×1024），覆盖到 16:9 画布后加一层暖白蒙版。

## 背景提示词

```text
Wide abstract technical blueprint background on warm off-white paper, very fine subtle grid,
a few translucent isometric 3D blocks connected by thin glowing teal and amber routing lines,
soft depth of field, generous clean negative space in the center, premium editorial presentation style,
minimal, calm, high-end, no text, no letters, no numbers, no labels, no icons, no logos, no watermark, 16:9
```

## 说明

- 图表随 README 语言切换：`README.md` 使用 `-zh`，`README.en.md` 使用 `-en`。
- GitHub 内联显示约 880px 宽，点击图片可查看 2560×1440 原图。
- 背景只负责质感与氛围；结构、箭头、文字全部由本地排版保证准确。
- 图里的流程、审查级别、汇报节奏与 `task-grading/SKILL.md`、`references/workflows.md` 保持一致；规则变更时同步改图。
