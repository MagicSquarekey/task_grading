# 图表资产 / Chart assets

README 使用的中英文图表。每张图 = **AI 生成的背景（无文字）+ 本地 HTML/CSS 精确排版**；所有标题、标签、数字都是本地渲染，不是 AI 生成。

| 图表 | 中文 | English |
|------|------|---------|
| 判级决策图 | `decision-zh.webp` | `decision-en.webp` |
| 使用 vs 不使用 | `compare-zh.webp` | `compare-en.webp` |
| 成本 vs 保障 | `quadrant-zh.webp` | `quadrant-en.webp` |
| 同一句提问 | `chat-zh.webp` | `chat-en.webp` |
| T1 六步流程 | `timeline-zh.webp` | `timeline-en.webp` |
| 接入方式分布 | `donut-zh.webp` | `donut-en.webp` |

## 设计规范

- 画布：1600×900（16:9），2× 渲染，导出 3200×1800 WebP（quality 88）。
- 字体：`Noto Sans SC` / `Microsoft YaHei`；标题 46px，正文 13.5–19px。
- 主色：墨色 `#14202b`、青色 `#0f8b8d`、琥珀 `#c26a05`、红色 `#b42318`、绿色 `#2f7d4f`、灰蓝 `#64748b`。
- 背景：`global:hy-image-3.5` 生成的无文字蓝图底图，1536×1024，覆盖到 16:9 画布。

## 背景提示词

```text
Wide abstract technical blueprint background on warm off-white paper, very fine subtle grid,
a few translucent isometric 3D blocks connected by thin glowing teal and amber routing lines,
soft depth of field, generous clean negative space in the center, premium editorial presentation style,
minimal, calm, high-end, no text, no letters, no numbers, no labels, no icons, no logos, no watermark, 16:9
```

## 说明

- 图表随 README 语言切换：`README.md` 使用 `-zh`，`README.en.md` 使用 `-en`。
- GitHub 内联显示约 880px 宽，点击图片可查看 3200×1800 原图。
- 背景只负责质感与氛围；结构、箭头、文字全部由本地排版保证准确。
