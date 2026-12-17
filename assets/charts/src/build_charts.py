#!/usr/bin/env python3
"""Render the README charts (zh/en) into assets/charts/*.webp.

Run: python -I assets/charts/src/build_charts.py
Needs Chrome/Chromium (set CHROME to override) and Pillow. Each chart is the
AI-generated, text-free background (src/bg.webp) plus HTML/CSS typeset locally:
every title, label, arrow and number comes from this file.
The outputs are committed; edit this file, not the .webp files.
"""

import math
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from string import Template

from PIL import Image

SRC = Path(__file__).resolve().parent
OUT_DIR = SRC.parent
BG = (SRC / "bg.webp").as_uri()

BASE_CSS = r"""
  :root{
    --ink:#14202b; --muted:#4f6270; --line:rgba(20,32,43,.10);
    --teal:#0b6f71; --teal-soft:#e6f5f3;
    --amber:#9a5200; --amber-soft:#fdf1e3;
    --red:#a51d14; --red-soft:#fbeae8;
    --green:#256b43; --green-soft:rgba(47,125,79,.10);
    --slate:#52657a; --slate-soft:#eef1f4;
    --card:rgba(255,255,255,.80);
  }
  *{box-sizing:border-box}
  html,body{margin:0;width:1280px;height:720px;overflow:hidden}
  body{font-family:"Noto Sans SC","Microsoft YaHei",sans-serif;color:var(--ink)}
  .stage{position:relative;width:1280px;height:720px;background:url("__BG__") center/cover no-repeat}
  .scrim{position:absolute;inset:0;background:linear-gradient(108deg,rgba(250,247,241,.90) 0%,rgba(250,247,241,.70) 52%,rgba(250,247,241,.18) 100%)}
  .frame{position:absolute;inset:28px;border-radius:26px;background:rgba(255,253,248,.60);border:1px solid rgba(11,111,113,.16);box-shadow:0 24px 70px rgba(20,32,43,.13);backdrop-filter:blur(7px)}
  .frame::before{content:"";position:absolute;left:0;right:0;top:0;height:4px;border-radius:26px 26px 0 0;background:linear-gradient(90deg,var(--teal),#59b8b0 45%,var(--amber))}
  .header{position:absolute;left:40px;top:46px;right:40px}
  .kicker{font-size:12px;font-weight:800;letter-spacing:.20em;color:var(--teal);text-transform:uppercase}
  h1{margin:8px 0 0;font-size:38px;line-height:1.12;font-weight:800;letter-spacing:-.01em}
  .sub{margin-top:8px;font-size:16px;line-height:1.45;color:var(--muted);max-width:980px}
  .content{position:absolute;left:40px;right:40px;top:160px;bottom:34px}
  .fill{display:flex;flex-direction:column;height:100%;min-height:0}
  .footer{position:absolute;left:40px;right:40px;bottom:13px;display:flex;align-items:center;justify-content:space-between;font-size:11px;font-weight:600;color:#5f7180;letter-spacing:.02em}
  .footer .dot{display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--teal);margin-right:6px;vertical-align:1px}
"""

SHELL = Template(r"""<!doctype html>
<html lang="$lang">
<head>
<meta charset="utf-8">
<style>$base_css$extra_css</style>
</head>
<body>
<div class="stage">
  <div class="scrim"></div>
  <div class="frame"></div>
  <div class="header">
    <div class="kicker">$kicker</div>
    <h1>$title</h1>
    <div class="sub">$sub</div>
  </div>
  <div class="content">$content</div>
  <div class="footer"><span><span class="dot"></span>$footer_left</span><span>github.com/MagicSquarekey/task_grading</span></div>
</div>
</body>
</html>
""")

DECISION_CSS = r"""
  .flow{display:flex;align-items:center;justify-content:center;gap:8px;margin-bottom:16px}
  .flow-step{padding:8px 14px;border-radius:999px;background:rgba(255,255,255,.84);border:1px solid var(--line);font-size:14px;font-weight:700;color:var(--ink);box-shadow:0 6px 16px rgba(20,32,43,.05);white-space:nowrap}
  .flow-step.accent{background:var(--teal);border-color:var(--teal);color:#fff}
  .flow-step.dark{background:var(--ink);border-color:var(--ink);color:#fff}
  .arrow{flex:0 0 auto;opacity:.55}
  .decision .grid{flex:1;min-height:0}
  .grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
  .card{position:relative;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:17px 15px 15px;box-shadow:0 12px 30px rgba(20,32,43,.06);overflow:hidden;display:flex;flex-direction:column}
  .card::before{content:"";position:absolute;left:0;right:0;top:0;height:5px;background:var(--accent)}
  .card-top{display:flex;align-items:center;gap:9px;margin-bottom:10px}
  .badge{display:inline-flex;align-items:center;justify-content:center;min-width:46px;height:28px;padding:0 9px;border-radius:8px;background:var(--accent);color:#fff;font-size:14px;font-weight:800;letter-spacing:.02em}
  .name{font-size:23px;font-weight:800;letter-spacing:-.01em}
  .trigger{font-size:16px;line-height:1.45;color:var(--muted);min-height:46px}
  .rule{height:1px;background:var(--line);margin:10px 0 9px}
  .meta{display:flex;flex-direction:column;justify-content:space-between;flex:1}
  .meta-row{display:flex;align-items:baseline;gap:8px}
  .meta-label{flex:0 0 44px;font-size:9.5px;font-weight:800;letter-spacing:.08em;color:#5f7180;text-transform:uppercase}
  :lang(en) .meta-label{flex-basis:62px;letter-spacing:.06em}
  .meta-value{font-size:15px;font-weight:700;line-height:1.35;white-space:nowrap}
  .meta-value small{font-weight:500;color:var(--muted);font-size:13px;margin-left:5px}
  .t4{--accent:var(--slate)}
  .t3{--accent:var(--teal)}
  .t2{--accent:var(--amber)}
  .t1{--accent:var(--red)}
  .callout{display:flex;align-items:center;gap:10px;margin-top:14px;padding:10px 14px;border-radius:13px;background:rgba(251,234,232,.88);border:1px solid rgba(165,29,20,.18);color:#711a13;font-size:14px;font-weight:600}
  .warn{flex:0 0 24px;width:24px;height:24px;border-radius:50%;background:var(--red);color:#fff;display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:800}
  .dims{display:flex;align-items:center;gap:10px;margin-top:11px;padding:9px 13px;border-radius:13px;background:rgba(255,255,255,.66);border:1px solid var(--line)}
  .dims-title{flex:0 0 auto;font-size:10px;font-weight:800;letter-spacing:.14em;color:var(--teal);text-transform:uppercase;padding-right:8px;border-right:1px solid var(--line)}
  .dim{display:flex;align-items:baseline;gap:6px;flex:1;min-width:0}
  .dim b{font-size:14px;font-weight:800;white-space:nowrap}
  .dim span{font-size:12.5px;line-height:1.35;color:var(--muted)}
  .examples{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:11px}
  .example{display:flex;align-items:center;gap:8px;padding:9px 12px;border-radius:11px;background:rgba(255,255,255,.64);border:1px solid var(--line);font-size:14px;color:var(--muted)}
  .example b{font-size:11px;font-weight:800;color:var(--teal);background:var(--teal-soft);border-radius:6px;padding:3px 6px;white-space:nowrap}
"""

DECISION = {
    "zh": {
        "kicker": "T1–T4 · Task Grading",
        "title": "任务分级决策图",
        "sub": "先判级，再动手。判级是内部动作，不向用户解释流程；拿不准时取较高一级。",
        "flow": ["用户请求", "四维判级", "T4 / T3 / T2 / T1", "匹配流程 + 审查"],
        "cards": [
            ("t4", "T4", "即时", "信息查询、简单问答、看日志", "直接回答", "", "无", "无 · 不建清单", "不汇报"),
            ("t3", "T3", "快速", "小 Bug、配置、文档、单文件小改", "2 步", "分析 → 执行", "0–1 个", "自检", "一句话"),
            ("t2", "T2", "标准", "功能优化、中等 Bug、接口", "4 步", "含方案确认", "2–3 个", "L2 · 独立审查", "阶段 + 下一步"),
            ("t1", "T1", "完整", "新功能、重构、架构变更、跨模块", "6 步", "不允许跳步", "多个", "L2–L3 · 独立审查", "每步完整"),
        ],
        "callout": "红线：生产写 / 删除 / 外发 / 安全机制 → 至少 T2，并暂停取得明确确认；不可逆且影响面大 → T1 + L3。",
        "dims": [("范围", "几个文件 / 模块 / 系统"), ("复杂度", "架构 / 多步 / 未知根因"),
                 ("风险", "生产 / 数据 / 不可逆"), ("意图", "要做 / 只看 / 只问")],
        "examples": [("这个函数干嘛的", "T4"), ("改个端口", "T3"), ("登录偶发 500", "T2"), ("加 RBAC", "T1")],
        "footer": "task_grading · 30 秒判级",
    },
    "en": {
        "kicker": "T1–T4 · Task Grading",
        "title": "Task grading decision map",
        "sub": "Grade first, then act. Grading stays internal; when unsure, take the higher level.",
        "flow": ["User request", "Four-dimension grading", "T4 / T3 / T2 / T1", "Matched workflow + review"],
        "cards": [
            ("t4", "T4", "Instant", "Information lookup, simple Q&A, logs", "Answer directly", "", "None", "None · no list", "Silent"),
            ("t3", "T3", "Quick", "Small bugs, config, docs, single-file edits", "2 steps", "analyze → execute", "0–1", "Self-check", "One line"),
            ("t2", "T2", "Standard", "Feature optimization, medium bugs, APIs, multi-file", "4 steps", "confirm option", "2–3", "L2 · independent", "Stage + next"),
            ("t1", "T1", "Full", "New features, refactors, architecture, cross-module", "6 steps", "no skipping", "Several", "L2–L3 · independent", "Every step"),
        ],
        "callout": "Red line: production write / delete / external send / security → at least T2, pause for explicit confirmation; irreversible and broad impact → T1 + L3.",
        "dims": [("Scope", "Files / modules / systems"), ("Complexity", "Architecture / multi-step"),
                 ("Risk", "Production / data / irreversible"), ("Intent", "Do / look / ask")],
        "examples": [("What does this do?", "T4"), ("Change a port", "T3"), ("Login 500", "T2"), ("Add RBAC", "T1")],
        "footer": "task_grading · 30-second grading",
    },
}

ARROW_SVG = '<svg class="arrow" width="38" height="14" viewBox="0 0 38 14" fill="none"><path d="M1 7h29M25 2l6 5-6 5" stroke="#0b6f71" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def decision(lang):
    d = DECISION[lang]
    flow = ""
    for i, step in enumerate(d["flow"]):
        cls = "flow-step dark" if i == 0 else ("flow-step accent" if i == 2 else "flow-step")
        flow += f'<div class="{cls}">{step}</div>'
        if i < len(d["flow"]) - 1:
            flow += ARROW_SVG
    cards = ""
    labels = ("流程", "子智能体", "审查", "汇报") if lang == "zh" else ("Flow", "Subagents", "Review", "Report")
    for cls, badge, name, trigger, flow_main, flow_sub, agents, review, report in d["cards"]:
        flow_html = flow_main + (f"<small>{flow_sub}</small>" if flow_sub else "")
        meta = "".join(
            f'<div class="meta-row"><span class="meta-label">{label}</span><span class="meta-value">{value}</span></div>'
            for label, value in zip(labels, (flow_html, agents, review, report))
        )
        cards += (
            f'<div class="card {cls}"><div class="card-top"><span class="badge">{badge}</span><span class="name">{name}</span></div>'
            f'<div class="trigger">{trigger}</div><div class="rule"></div><div class="meta">{meta}</div></div>'
        )
    dims = "".join(f'<div class="dim"><b>{k}</b><span>{v}</span></div>' for k, v in d["dims"])
    content = (
        f'<div class="fill decision"><div class="flow">{flow}</div><div class="grid">{cards}</div>'
        f'<div class="callout"><span class="warn">!</span><span>{d["callout"]}</span></div>'
        f'<div class="dims"><div class="dims-title">{"四维判级" if lang == "zh" else "Four dimensions"}</div>{dims}</div>'
        f'<div class="examples">' + "".join(f'<div class="example"><b>{b}</b>{a}</div>' for a, b in d["examples"]) + '</div></div>'
    )
    return d["kicker"], d["title"], d["sub"], content, DECISION_CSS, d["footer"]


COMPARE_CSS = r"""
  .compare{display:grid;grid-template-columns:1fr 56px 1fr;gap:12px;flex:1;min-height:0}
  .lane{border-radius:18px;padding:16px;border:1px solid;display:flex;flex-direction:column;overflow:hidden}
  .lane.without{background:rgba(238,241,244,.60);border-color:rgba(82,101,122,.18)}
  .lane.with{background:rgba(230,245,243,.60);border-color:rgba(11,111,113,.20)}
  .lane-head{display:flex;flex-direction:column;gap:2px}
  .lane-kicker{font-size:10px;font-weight:800;letter-spacing:.16em;text-transform:uppercase}
  .lane.without .lane-kicker{color:var(--slate)}
  .lane.with .lane-kicker{color:var(--teal)}
  .lane-title{font-size:21px;font-weight:800;letter-spacing:-.01em}
  .steps{position:relative;display:flex;flex-direction:column;gap:8px;margin-top:10px;flex:1}
  .steps::before{content:"";position:absolute;left:25px;top:16px;bottom:16px;width:2px;background:rgba(20,32,43,.10)}
  .lane.with .steps::before{background:rgba(11,111,113,.22)}
  .step{position:relative;display:flex;flex:1;gap:10px;align-items:center;padding:9px 11px;border-radius:11px;background:rgba(255,255,255,.82);border:1px solid var(--line)}
  .num{position:relative;z-index:1;flex:0 0 30px;width:30px;height:30px;border-radius:50%;background:#fff;border:2px solid var(--slate);display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:800;color:var(--slate)}
  .lane.with .num{border-color:var(--teal);color:var(--teal)}
  .step b{display:block;font-size:17px;font-weight:800;line-height:1.25}
  .step div span{display:block;font-size:14px;color:var(--muted);line-height:1.35;margin-top:2px}
  .step.bad{border-color:rgba(165,29,20,.18);background:rgba(251,234,232,.72)}
  .step.good{border-color:rgba(37,107,67,.18);background:rgba(47,125,79,.08)}
  .verdict{margin-top:9px;padding:9px 12px;border-radius:10px;font-size:13.5px;font-weight:800;text-align:center;letter-spacing:.02em}
  .verdict.bad{background:var(--red-soft);color:var(--red);border:1px solid rgba(165,29,20,.18)}
  .verdict.good{background:var(--green-soft);color:var(--green);border:1px solid rgba(37,107,67,.20)}
  .vs{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px}
  .vs-line{width:1px;flex:1;background:linear-gradient(180deg,transparent,rgba(20,32,43,.18),transparent)}
  .vs-badge{width:44px;height:44px;border-radius:50%;background:var(--ink);color:#fff;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:800;letter-spacing:.04em;box-shadow:0 8px 18px rgba(20,32,43,.18)}
  .bottom-note{margin-top:11px;padding:10px 14px;border-radius:11px;background:rgba(255,255,255,.70);border:1px solid var(--line);font-size:13.5px;color:var(--muted);line-height:1.45}
  .bottom-note b{color:var(--ink);font-weight:800}
"""

COMPARE = {
    "zh": {
        "kicker": "Adoption · With vs Without",
        "title": "使用 skill vs 不使用 skill",
        "sub": "同一句请求，差别不在模型能力，而在流程是否可预测。",
        "without_title": "不使用 skill",
        "without_kicker": "Without",
        "without_steps": [
            ("同一句请求", "用户提出需求"),
            ("模型按默认习惯处理", "可能直接答，也可能过度规划"),
            ("没有显式判级与独立审查", "流程轻重取决于模型和上下文"),
            ("结果随模型 / 编辑器 / 上下文波动", "快慢、详略、审查覆盖都不可预测"),
        ],
        "without_verdict": "结果：不可预测",
        "with_title": "使用 T1–T4 skill",
        "with_kicker": "With",
        "with_steps": [
            ("同一句请求", "用户提出需求"),
            ("四维判级", "范围 / 复杂度 / 风险 / 意图"),
            ("匹配流程 + 独立审查", "T4 直答、T3 直接做、T2/T1 走流程"),
            ("可预测的交付与汇报", "T4 不汇报、T3 一句话、T2/T1 阶段汇报"),
        ],
        "with_verdict": "结果：可预测",
        "note": "<b>它不改变：</b>模型能力；<b>它改变：</b>流程轻重 / 审查者 / 汇报时机。",
        "footer": "task_grading · 采用前后的差别",
    },
    "en": {
        "kicker": "Adoption · With vs Without",
        "title": "Using the skill vs. not using it",
        "sub": "With the same request, the difference is not model capability — it is whether the process is predictable.",
        "without_title": "Without the skill",
        "without_kicker": "Without",
        "without_steps": [
            ("Same request", "The user asks"),
            ("Model follows default habits", "May answer directly, or over-plan"),
            ("No explicit grading or independent review", "Process weight depends on the model and context"),
            ("Outcome varies by model / editor / context", "Speed, depth, and review coverage are unpredictable"),
        ],
        "without_verdict": "Outcome: unpredictable",
        "with_title": "With the T1–T4 skill",
        "with_kicker": "With",
        "with_steps": [
            ("Same request", "The user asks"),
            ("Four-dimension grading", "Scope / complexity / risk / intent"),
            ("Matched workflow + independent review", "T4 direct, T3 direct, T2/T1 full workflow"),
            ("Predictable delivery and reporting", "T4 silent, T3 one line, T2/T1 stage reports"),
        ],
        "with_verdict": "Outcome: predictable",
        "note": "<b>What it does not change:</b> model capability. <b>What it changes:</b> process weight / reviewer / reporting timing.",
        "footer": "task_grading · before vs after adoption",
    },
}


def compare(lang):
    d = COMPARE[lang]
    def lane(cls, kicker, title, steps, verdict, verdict_cls):
        items = ""
        for i, (b, s) in enumerate(steps, 1):
            step_cls = "step"
            if cls == "without" and i == len(steps):
                step_cls += " bad"
            if cls == "with" and i == len(steps):
                step_cls += " good"
            items += f'<div class="{step_cls}"><span class="num">{i}</span><div><b>{b}</b><span>{s}</span></div></div>'
        return (
            f'<div class="lane {cls}"><div class="lane-head"><span class="lane-kicker">{kicker}</span>'
            f'<span class="lane-title">{title}</span></div><div class="steps">{items}</div>'
            f'<div class="verdict {verdict_cls}">{verdict}</div></div>'
        )
    content = (
        '<div class="fill"><div class="compare">'
        + lane("without", d["without_kicker"], d["without_title"], d["without_steps"], d["without_verdict"], "bad")
        + '<div class="vs"><div class="vs-line"></div><div class="vs-badge">VS</div><div class="vs-line"></div></div>'
        + lane("with", d["with_kicker"], d["with_title"], d["with_steps"], d["with_verdict"], "good")
        + '</div>'
        + f'<div class="bottom-note">{d["note"]}</div></div>'
    )
    return d["kicker"], d["title"], d["sub"], content, COMPARE_CSS, d["footer"]


QUADRANT_CSS = r"""
  .quad-wrap{display:grid;grid-template-columns:1.55fr 1fr;gap:16px;height:100%}
  .quad-chart{border-radius:18px;background:rgba(255,255,255,.58);border:1px solid var(--line);padding:6px;box-shadow:0 12px 30px rgba(20,32,43,.06)}
  .quad-chart svg{width:100%;height:100%;display:block}
  .quad-side{display:flex;flex-direction:column;gap:9px;min-width:0}
  .side-title{font-size:11px;font-weight:800;letter-spacing:.14em;color:var(--teal);text-transform:uppercase;margin:2px 0 2px}
  .legend{display:flex;flex-direction:column;gap:8px;flex:1;min-height:0}
  .legend-row{display:flex;flex:1;gap:10px;align-items:center;padding:10px 12px;border-radius:12px;background:rgba(255,255,255,.78);border:1px solid var(--line)}
  .legend-dot{flex:0 0 12px;width:12px;height:12px;border-radius:4px}
  .legend-row b{display:block;font-size:18px;font-weight:800;line-height:1.25}
  .legend-row span{display:block;font-size:14px;color:var(--muted);line-height:1.35;margin-top:2px}
  .read-guide{padding:11px 13px;border-radius:12px;background:rgba(255,255,255,.70);border:1px solid var(--line);font-size:13px;line-height:1.45;color:var(--muted)}
  .read-guide b{display:block;font-size:10px;letter-spacing:.12em;text-transform:uppercase;color:var(--teal);margin-bottom:4px}
  .side-note{padding:11px 13px;border-radius:12px;background:rgba(230,245,243,.80);border:1px solid rgba(11,111,113,.18);font-size:13.5px;font-weight:700;color:#0b5f61;line-height:1.4}
"""

QUADRANT = {
    "zh": {
        "kicker": "Trade-off · Cost vs Assurance",
        "title": "分级取舍：成本 vs 保障",
        "sub": "T4 追求零流程成本；T3 用最小流程换可逆；T2/T1 把成本花在需求、审查和验收上。",
        "quadrants": ["理想区", "重流程区", "轻流程区", "过度流程区"],
        "x_labels": ("低流程成本", "高流程成本"),
        "y_title": "保障强度",
        "points": [
            ("T4 即时", 0.12, 0.15, "#52657a", "right", 88),
            ("T3 快速", 0.32, 0.38, "#0b6f71", "left", 88),
            ("T2 标准", 0.62, 0.72, "#9a5200", "right", 88),
            ("T1 完整", 0.88, 0.86, "#a51d14", "left", 88),
        ],
        "legend_title": "四级定位",
        "legend": [
            ("T4 即时", "零流程成本；只读问答", "#52657a"),
            ("T3 快速", "最小流程；单点、可逆", "#0b6f71"),
            ("T2 标准", "需求 + 审查 + 验收", "#9a5200"),
            ("T1 完整", "跨模块 / 架构 / 高风险", "#a51d14"),
        ],
        "guide": "<b>怎么读</b>横轴是流程成本，纵轴是保障强度。越往右上，流程越重；不是越高越好，而是匹配任务。",
        "note": "拿不准时取较高一级。",
        "footer": "task_grading · 成本与保障",
    },
    "en": {
        "kicker": "Trade-off · Cost vs Assurance",
        "title": "The trade-off: cost vs. assurance",
        "sub": "T4 aims for zero process cost; T3 spends the minimum for reversibility; T2/T1 spend it on requirements, review, and acceptance.",
        "quadrants": ["Sweet spot", "Heavy process", "Light process", "Over-processing"],
        "x_labels": ("Low process cost", "High process cost"),
        "y_title": "Assurance",
        "points": [
            ("T4 Instant", 0.12, 0.15, "#52657a", "right", 112),
            ("T3 Quick", 0.32, 0.38, "#0b6f71", "left", 112),
            ("T2 Standard", 0.62, 0.72, "#9a5200", "right", 126),
            ("T1 Full", 0.88, 0.86, "#a51d14", "left", 96),
        ],
        "legend_title": "Where each level sits",
        "legend": [
            ("T4 Instant", "Zero process cost; read-only Q&A", "#52657a"),
            ("T3 Quick", "Minimum process; single point, reversible", "#0b6f71"),
            ("T2 Standard", "Requirements + review + acceptance", "#9a5200"),
            ("T1 Full", "Cross-module / architecture / high risk", "#a51d14"),
        ],
        "guide": "<b>How to read</b>The x-axis is process cost; the y-axis is assurance. Up and to the right means heavier process — not better, just matched to the task.",
        "note": "When unsure, take the higher level.",
        "footer": "task_grading · cost vs assurance",
    },
}


def quadrant(lang):
    d = QUADRANT[lang]
    x0, x1, y0, y1 = 62, 622, 40, 420
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    q = d["quadrants"]
    svg = f'''<svg viewBox="0 0 640 472" font-family="Noto Sans SC, Microsoft YaHei, sans-serif">
<defs><filter id="dotShadow" x="-50%" y="-50%" width="200%" height="200%"><feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="#14202b" flood-opacity=".22"/></filter></defs>
<rect x="{x0}" y="{y0}" width="{mx-x0}" height="{my-y0}" fill="#e6f5f3" opacity=".74"/>
<rect x="{mx}" y="{y0}" width="{x1-mx}" height="{my-y0}" fill="#fdf1e3" opacity=".82"/>
<rect x="{x0}" y="{my}" width="{mx-x0}" height="{y1-my}" fill="#eef1f4" opacity=".80"/>
<rect x="{mx}" y="{my}" width="{x1-mx}" height="{y1-my}" fill="#fbeae8" opacity=".74"/>
<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="none" stroke="#14202b" stroke-opacity=".18" stroke-width="1.5"/>
<line x1="{mx}" y1="{y0}" x2="{mx}" y2="{y1}" stroke="#14202b" stroke-opacity=".16" stroke-width="1.5" stroke-dasharray="6 6"/>
<line x1="{x0}" y1="{my}" x2="{x1}" y2="{my}" stroke="#14202b" stroke-opacity=".16" stroke-width="1.5" stroke-dasharray="6 6"/>
<text x="{x0+11}" y="{y0+24}" font-size="13.5" font-weight="700" fill="#4f6270" letter-spacing=".03em">{q[0]}</text>
<text x="{mx+11}" y="{y0+24}" font-size="13.5" font-weight="700" fill="#8a5a12" letter-spacing=".03em">{q[1]}</text>
<text x="{x0+11}" y="{my+24}" font-size="13.5" font-weight="700" fill="#4f6270" letter-spacing=".03em">{q[2]}</text>
<text x="{mx+11}" y="{my+24}" font-size="13.5" font-weight="700" fill="#8a3a32" letter-spacing=".03em">{q[3]}</text>
<text x="{x0}" y="{y1+26}" font-size="12.5" font-weight="700" fill="#4f6270">{d["x_labels"][0]}</text>
<text x="{x1}" y="{y1+26}" font-size="12.5" font-weight="700" fill="#4f6270" text-anchor="end">{d["x_labels"][1]}</text>
<text x="15" y="{(y0+y1)/2}" font-size="11.5" font-weight="700" fill="#5f7180" text-anchor="middle" transform="rotate(-90 15 {(y0+y1)/2})">{d["y_title"]}</text>
<text x="54" y="{y0+4}" font-size="12" font-weight="700" fill="#4f6270" text-anchor="end">{"高" if lang == "zh" else "High"}</text>
<text x="54" y="{y1+4}" font-size="12" font-weight="700" fill="#4f6270" text-anchor="end">{"低" if lang == "zh" else "Low"}</text>
'''
    for label, px, py, color, side, lw in d["points"]:
        x = x0 + px * (x1 - x0)
        y = y1 - py * (y1 - y0)
        if side == "right":
            rect = f'<rect x="{x+14:.1f}" y="{y-14:.1f}" width="{lw}" height="28" rx="8" fill="#fffdf8" stroke="{color}" stroke-opacity=".30"/>'
            text = f'<text x="{x+23:.1f}" y="{y+5:.1f}" font-size="14" font-weight="700" fill="#14202b">{label}</text>'
        else:
            rect = f'<rect x="{x-14-lw:.1f}" y="{y-14:.1f}" width="{lw}" height="28" rx="8" fill="#fffdf8" stroke="{color}" stroke-opacity=".30"/>'
            text = f'<text x="{x-23:.1f}" y="{y+5:.1f}" font-size="14" font-weight="700" fill="#14202b" text-anchor="end">{label}</text>'
        svg += f'<g><circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{color}" stroke="#fff" stroke-width="3" filter="url(#dotShadow)"/>{rect}{text}</g>'
    svg += "</svg>"
    legend = "".join(
        f'<div class="legend-row"><span class="legend-dot" style="background:{c}"></span><div><b>{n}</b><span>{desc}</span></div></div>'
        for n, desc, c in d["legend"]
    )
    content = (
        f'<div class="quad-wrap"><div class="quad-chart">{svg}</div><div class="quad-side">'
        f'<div class="side-title">{d["legend_title"]}</div><div class="legend">{legend}</div>'
        f'<div class="read-guide">{d["guide"]}</div><div class="side-note">{d["note"]}</div></div></div>'
    )
    return d["kicker"], d["title"], d["sub"], content, QUADRANT_CSS, d["footer"]


CHAT_CSS = r"""
  .chat-wrap{display:flex;flex-direction:column;gap:12px;flex:1;min-height:0}
  .chat-lane{display:grid;grid-template-columns:150px 1fr;gap:14px;align-items:center;padding:13px 15px;border-radius:17px;border:1px solid;flex:1;min-height:0}
  .chat-lane.without{background:rgba(238,241,244,.60);border-color:rgba(82,101,122,.18)}
  .chat-lane.with{background:rgba(230,245,243,.60);border-color:rgba(11,111,113,.20)}
  .chat-label{display:flex;flex-direction:column;gap:3px}
  .chat-label .kicker{font-size:10px;font-weight:800;letter-spacing:.16em;text-transform:uppercase}
  .chat-lane.without .kicker{color:var(--slate)}
  .chat-lane.with .kicker{color:var(--teal)}
  .chat-label b{font-size:22px;font-weight:800;line-height:1.2}
  .chat-label span{font-size:13px;color:var(--muted)}
  .chat-body{display:grid;grid-template-columns:1fr 190px;gap:16px;align-items:center;min-width:0}
  .bubbles{display:flex;align-items:center;gap:8px;min-width:0}
  .bubble{padding:10px 13px;border-radius:13px;font-size:16px;line-height:1.35;box-shadow:0 6px 16px rgba(20,32,43,.06);max-width:310px}
  :lang(zh) .bubble{font-size:18px;padding:11px 15px;max-width:none}
  .bubble.user{background:var(--ink);color:#fff;border-bottom-right-radius:4px}
  .bubble.ai{background:rgba(255,255,255,.88);border:1px solid var(--line)}
  .bubble.process{background:var(--amber-soft);border:1px dashed rgba(154,82,0,.38)}
  .bubble.long{background:rgba(255,255,255,.88);border:1px solid rgba(165,29,20,.18)}
  .bubble.answer{background:var(--teal-soft);border:1px solid rgba(11,111,113,.30);font-weight:700}
  .h-arrow{flex:0 0 auto;opacity:.55}
  .outcome{padding:14px 15px;border-radius:13px;border:1px solid;display:flex;flex-direction:column;gap:4px}
  .outcome .label{font-size:10px;font-weight:800;letter-spacing:.14em;text-transform:uppercase}
  .outcome b{font-size:22px;font-weight:800;line-height:1.15}
  .outcome span{font-size:12.5px;line-height:1.35}
  .outcome.bad{background:var(--red-soft);border-color:rgba(165,29,20,.18);color:#711a13}
  .outcome.bad .label{color:var(--red)}
  .outcome.good{background:var(--green-soft);border-color:rgba(37,107,67,.20);color:#1b5537}
  .outcome.good .label{color:var(--green)}
  .bottom-note{margin-top:11px;padding:10px 14px;border-radius:11px;background:rgba(255,255,255,.72);border:1px solid var(--line);font-size:13.5px;color:var(--muted);line-height:1.45}
  .bottom-note b{color:var(--ink);font-weight:800}
"""

CHAT = {
    "zh": {
        "kicker": "Behavior · Same Question",
        "title": "同一句提问，两种处理",
        "sub": "问题：这个函数是干嘛的？",
        "without": ("无分级 AI", "默认行为", [
            ("user", "这个函数是干嘛的？"),
            ("process", "建清单、派子智能体、写方案"),
            ("long", "长报告 + 流程说明"),
        ], "不可预测", "流程开销高 · 等待长报告", "bad"),
        "with": ("T1–T4 AI", "分级处理", [
            ("user", "这个函数是干嘛的？"),
            ("process", "四维判级 → T4"),
            ("answer", "直接回答（T4）"),
        ], "可预测", "零流程开销 · 直接回答", "good"),
        "note": "<b>T4 不建清单、不派子智能体、不写文件；</b>只有 T1/T2 才走完整流程。",
        "footer": "task_grading · 同一句提问",
    },
    "en": {
        "kicker": "Behavior · Same Question",
        "title": "One question, two behaviors",
        "sub": "Question: What does this function do?",
        "without": ("Ungraded AI", "Default behavior", [
            ("user", "What does this function do?"),
            ("process", "Build a plan, spawn subagents, draft options"),
            ("long", "Long report + process narration"),
        ], "Unpredictable", "High overhead · waiting for the report", "bad"),
        "with": ("T1–T4 AI", "Graded handling", [
            ("user", "What does this function do?"),
            ("process", "Four-dimension grading → T4"),
            ("answer", "Direct answer (T4)"),
        ], "Predictable", "Zero overhead · direct answer", "good"),
        "note": "<b>T4 builds no task list, spawns no subagents, writes no files;</b> only T1/T2 run the full workflow.",
        "footer": "task_grading · one question",
    },
}

H_ARROW = '<svg class="h-arrow" width="26" height="12" viewBox="0 0 26 12" fill="none"><path d="M1 6h19M15 2l5 4-5 4" stroke="#0b6f71" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def chat(lang):
    d = CHAT[lang]
    def lane(cls, info):
        name, sub, bubbles, outcome_title, outcome_desc, outcome_cls = info
        bubble_html = ""
        for i, (kind, text) in enumerate(bubbles):
            bubble_html += f'<div class="bubble {kind}">{text}</div>'
            if i < len(bubbles) - 1:
                bubble_html += H_ARROW
        return (
            f'<div class="chat-lane {cls}"><div class="chat-label"><span class="kicker">{cls.upper()}</span>'
            f'<b>{name}</b><span>{sub}</span></div><div class="chat-body"><div class="bubbles">{bubble_html}</div>'
            f'<div class="outcome {outcome_cls}"><span class="label">{"结果" if lang == "zh" else "Outcome"}</span>'
            f'<b>{outcome_title}</b><span>{outcome_desc}</span></div></div></div>'
        )
    content = (
        '<div class="fill"><div class="chat-wrap">'
        + lane("without", d["without"])
        + lane("with", d["with"])
        + '</div>'
        + f'<div class="bottom-note">{d["note"]}</div></div>'
    )
    return d["kicker"], d["title"], d["sub"], content, CHAT_CSS, d["footer"]


TIMELINE_CSS = r"""
  .tl{gap:12px}
  .tl-t1{position:relative;flex:1;min-height:0;padding-top:14px}
  .tl-line{position:absolute;left:8.33%;right:8.33%;top:30px;height:3px;background:linear-gradient(90deg,var(--teal),#59b8b0 45%,var(--amber));border-radius:2px;opacity:.78}
  .tl-steps{position:relative;z-index:1;display:grid;grid-template-columns:repeat(6,1fr);gap:12px;height:100%}
  .tl-step{display:flex;flex-direction:column;align-items:center;min-width:0}
  .tl-num{flex:0 0 auto;width:36px;height:36px;border-radius:50%;background:#fff;border:2px solid var(--teal);color:var(--teal);display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:800;margin-bottom:12px;box-shadow:0 6px 16px rgba(20,32,43,.10)}
  .tl-step:nth-child(2) .tl-num{border-color:var(--amber);color:var(--amber)}
  .tl-step:nth-child(4) .tl-num{border-color:var(--red);color:var(--red)}
  .tl-card{width:100%;flex:1;min-height:0;padding:13px 12px 12px;border-radius:14px;background:rgba(255,255,255,.80);border:1px solid var(--line);box-shadow:0 10px 24px rgba(20,32,43,.05);display:flex;flex-direction:column}
  .tl-card .step-label{font-size:10px;font-weight:800;letter-spacing:.14em;color:#5f7180;text-transform:uppercase}
  .tl-card h3{font-size:17px;font-weight:800;line-height:1.25;margin:6px 0 5px}
  .tl-card p{font-size:14px;line-height:1.35;color:var(--muted);margin:0}
  .tl-out{margin-top:9px;padding-top:7px;border-top:1px solid var(--line);font-size:12.5px;line-height:1.35;color:var(--ink);font-weight:600}
  .tl-out b{display:block;font-size:9.5px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--teal);margin-bottom:2px}
  .tl-badge{display:inline-flex;align-items:center;gap:6px;align-self:flex-start;margin-top:auto;padding:4px 9px;border-radius:999px;font-size:10.5px;font-weight:800;line-height:1.3;white-space:nowrap;background:var(--slate-soft);color:var(--slate);border:1px solid rgba(82,101,122,.22)}
  .tl-badge::before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor}
  .tl-badge.user{background:var(--amber-soft);color:#7a4100;border-color:rgba(154,82,0,.26)}
  .tl-badge.review{background:var(--red-soft);color:#7a1a13;border-color:rgba(165,29,20,.22)}
  .ladder{flex:0 0 auto;display:flex;flex-direction:column;gap:7px}
  .ladder-title{display:flex;align-items:center;gap:10px;font-size:11px;font-weight:800;letter-spacing:.14em;color:var(--teal);text-transform:uppercase}
  .ladder-title::after{content:"";flex:1;height:1px;background:var(--line)}
  .lrow{display:grid;grid-template-columns:150px 1fr;gap:12px;align-items:center;height:48px}
  .lrow-label{display:flex;align-items:center;gap:9px;font-size:14px;font-weight:800;white-space:nowrap}
  .lrow-label span{font-size:13px;font-weight:600;color:var(--muted)}
  .lrow-label .lv{display:inline-flex;align-items:center;justify-content:center;min-width:40px;height:24px;padding:0 7px;border-radius:7px;font-size:12.5px;font-weight:800;color:#fff;background:var(--accent)}
  .track{display:flex;gap:4px;align-items:center;height:42px}
  .seg,.ghost,.slot{flex:0 0 calc((100% - 20px)/6);height:42px}
  .seg,.ghost{border-radius:10px;border:1px solid}
  .seg{display:flex;align-items:center;justify-content:center;gap:5px;white-space:nowrap;overflow:hidden;background:var(--soft);border-color:var(--bd);color:var(--accent)}
  .seg b{font-size:14px;font-weight:800}
  .seg span{font-size:12.5px;font-weight:600}
  .ghost{border-style:dashed;border-color:rgba(20,32,43,.16)}
  .slot{display:flex;align-items:center}
  .pill{display:inline-flex;align-items:center;height:34px;padding:0 15px;border-radius:999px;background:var(--soft);border:1px solid var(--bd);color:var(--accent);font-size:13px;font-weight:800;white-space:nowrap}
  .t1{--accent:var(--red);--soft:#fbeae8;--bd:rgba(165,29,20,.24)}
  .t2{--accent:var(--amber);--soft:#fdf1e3;--bd:rgba(154,82,0,.26)}
  .t3{--accent:var(--teal);--soft:#e6f5f3;--bd:rgba(11,111,113,.26)}
  .t4{--accent:var(--slate);--soft:#eef1f4;--bd:rgba(82,101,122,.28)}
"""

TIMELINE = {
    "zh": {
        "kicker": "Process · Length by Level",
        "title": "各级流程长度",
        "sub": "T1 六步 → T2 四步 → T3 两步 → T4 直接回答；T1 不允许跳步。",
        "steps": [
            ("需求理解", "找遗漏、边界、歧义", "需求简报 + 验收标准", "多个子智能体", ""),
            ("方案对决", "多角度出方案，展示对比", "方案对比 + 用户选择", "子智能体 → 用户选择", "user"),
            ("技术方案", "拆分任务、确认粒度", "任务清单 + 涉及文件", "多个子智能体", ""),
            ("编码执行", "子智能体执行，独立审查", "代码 + 审查记录", "执行者 ≠ 审查者", "review"),
            ("测试验收", "多角度测试验证", "测试结果 + 验收结论", "多个子智能体", ""),
            ("完成报告", "多角度总结并汇总", "最终报告", "子智能体 + 主智能体", ""),
        ],
        "ladder_title": "长度对照 · 一格 = 一步",
        "step_word": "步",
        "t1": [("需求理解", ""), ("方案对决", ""), ("技术方案", ""), ("编码 + 审查", ""), ("测试验收", ""), ("完成报告", "")],
        "t2": [("需求理解", ""), ("方案对决", "· 用户确认"), ("编码 + 审查", ""), ("完成报告", "")],
        "t3": [("分析", ""), ("执行 + 自检", "")],
        "t4_pill": "直接回答",
        "footer": "task_grading · 各级流程长度",
    },
    "en": {
        "kicker": "Process · Length by Level",
        "title": "Workflow length by level",
        "sub": "T1 six steps → T2 four → T3 two → T4 direct answer. T1 steps cannot be skipped.",
        "steps": [
            ("Requirement review", "Find gaps, boundaries, ambiguity", "Brief + acceptance criteria", "Several subagents", ""),
            ("Option comparison", "Subagents draft options to compare", "Options + user choice", "Subagents → user picks", "user"),
            ("Technical plan", "Split tasks, confirm granularity", "Task list + files", "Several subagents", ""),
            ("Implementation", "Subagents code; separate reviewer", "Code + review record", "Executor ≠ reviewer", "review"),
            ("Testing & acceptance", "Test from several angles", "Test results + verdict", "Several subagents", ""),
            ("Final report", "Summarize; main agent consolidates", "Final report", "Subagents + main agent", ""),
        ],
        "ladder_title": "Length by level · one cell = one step",
        "step_word": "steps",
        "t1": [("Requirements", ""), ("Options", ""), ("Plan", ""), ("Code + review", ""), ("Test", ""), ("Report", "")],
        "t2": [("Requirements", ""), ("Options", "· user confirms"), ("Code + review", ""), ("Report", "")],
        "t3": [("Analyze", ""), ("Execute + self-check", "")],
        "t4_pill": "Direct answer",
        "footer": "task_grading · length by level",
    },
}


def timeline(lang):
    d = TIMELINE[lang]
    zh = lang == "zh"
    steps = ""
    for i, (title, desc, output, actor, actor_cls) in enumerate(d["steps"], 1):
        steps += (
            f'<div class="tl-step"><div class="tl-num">{i}</div><div class="tl-card">'
            f'<div class="step-label">Step {i:02d}</div><h3>{title}</h3><p>{desc}</p>'
            f'<div class="tl-out"><b>{"产出" if zh else "Output"}</b>{output}</div>'
            f'<span class="tl-badge {actor_cls}">{actor}</span></div></div>'
        )
    ladder = f'<div class="ladder-title">{d["ladder_title"]}</div>'
    for lv, n in (("t1", 6), ("t2", 4), ("t3", 2)):
        cells = "".join(
            f'<div class="seg"><b>{a}</b>{f"<span>{b}</span>" if b else ""}</div>' for a, b in d[lv]
        ) + '<div class="ghost"></div>' * (6 - n)
        ladder += (
            f'<div class="lrow {lv}"><div class="lrow-label"><span class="lv">{lv.upper()}</span>'
            f'<span>{n} {d["step_word"]}</span></div><div class="track">{cells}</div></div>'
        )
    ladder += (
        f'<div class="lrow t4"><div class="lrow-label"><span class="lv">T4</span><span>0 {d["step_word"]}</span></div>'
        f'<div class="track"><div class="slot"><span class="pill">{d["t4_pill"]}</span></div>'
        + '<div class="ghost"></div>' * 5 + '</div></div>'
    )
    content = (
        f'<div class="fill tl"><div class="tl-t1"><div class="tl-line"></div><div class="tl-steps">{steps}</div></div>'
        f'<div class="ladder">{ladder}</div></div>'
    )
    return d["kicker"], d["title"], d["sub"], content, TIMELINE_CSS, d["footer"]


DONUT_CSS = r"""
  .donut-wrap{display:grid;grid-template-columns:1fr 1.1fr;gap:20px;height:100%;align-items:center}
  .donut{position:relative;width:440px;height:440px;margin:0 auto}
  .donut svg{width:100%;height:100%;display:block}
  .donut-center{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;pointer-events:none}
  .donut-center b{font-size:58px;line-height:1;font-weight:800;letter-spacing:-.03em}
  .donut-center span{font-size:14px;color:var(--muted);margin-top:4px;font-weight:600}
  .donut-legend{display:flex;flex-direction:column;gap:9px;min-width:0}
  .dl-row{display:flex;gap:11px;align-items:flex-start;padding:11px 13px;border-radius:13px;background:rgba(255,255,255,.78);border:1px solid var(--line)}
  .dl-dot{flex:0 0 12px;width:12px;height:12px;border-radius:3px;margin-top:4px}
  .dl-main{min-width:0;flex:1}
  .dl-main b{font-size:18px;font-weight:800;line-height:1.25}
  .dl-main p{font-size:13.5px;line-height:1.35;color:var(--muted);margin:2px 0 0}
  .dl-count{font-size:22px;font-weight:800;line-height:1;margin-left:6px}
  .dl-summary{padding:10px 12px;border-radius:12px;background:rgba(255,255,255,.66);border:1px solid var(--line)}
  .dl-summary-head{display:flex;align-items:baseline;justify-content:space-between;font-size:10px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--teal)}
  .dl-summary-head span{font-size:16px;letter-spacing:0;color:var(--ink)}
  .dl-bar{display:flex;height:8px;border-radius:999px;overflow:hidden;margin:7px 0 5px;background:rgba(20,32,43,.06)}
  .dl-bar i{display:block;height:100%}
  .dl-summary p{font-size:12.5px;line-height:1.35;color:var(--muted);margin:0}
  .dl-note{padding:10px 12px;border-radius:11px;background:rgba(230,245,243,.70);border:1px solid rgba(11,111,113,.16);font-size:12.5px;font-weight:600;color:#0b5f61}
"""

DONUT = {
    "zh": {
        "kicker": "Support · 15 Integrations",
        "title": "接入方式分布",
        "sub": "15 种接入方式：3 种原生技能、11 种编辑器规则、1 种通用兜底。",
        "center": ("15", "接入方式"),
        "rows": [
            ("原生技能 SKILL.md", 3, "ZCode / Claude Code / Codex", "#0b6f71"),
            ("编辑器规则文件", 11, "Cursor、Copilot、Cline 等 11 种", "#9a5200"),
            ("AGENTS.md / 通用提示词", 1, "任意聊天工具", "#52657a"),
        ],
        "summary_title": "覆盖",
        "summary_text": "3 原生技能 · 11 规则文件 · 1 通用兜底",
        "note": "格式核对日期：2026-12-03。未列出的编辑器优先用 AGENTS.md 或通用 PROMPT.md。",
        "footer": "task_grading · 15 种接入方式",
    },
    "en": {
        "kicker": "Support · 15 Integrations",
        "title": "Integration mix",
        "sub": "15 integration targets: 3 native skills, 11 editor rule files, 1 universal fallback.",
        "center": ("15", "integrations"),
        "rows": [
            ("Native skill (SKILL.md)", 3, "ZCode / Claude Code / Codex", "#0b6f71"),
            ("Editor rule file", 11, "Cursor, Copilot, Cline, … (11)", "#9a5200"),
            ("AGENTS.md / universal prompt", 1, "Any chat tool", "#52657a"),
        ],
        "summary_title": "Coverage",
        "summary_text": "3 native skills · 11 rule files · 1 universal fallback",
        "note": "Formats verified 2026-12-03. Unlisted editors: use AGENTS.md or the universal PROMPT.md.",
        "footer": "task_grading · 15 integrations",
    },
}


def donut(lang):
    d = DONUT[lang]
    cx = cy = 300
    r = 190
    sw = 58
    C = 2 * math.pi * r
    gap = 8
    fracs = [3 / 15, 11 / 15, 1 / 15]
    colors = ["#0b6f71", "#9a5200", "#52657a"]
    offset = 0.0
    segs = ""
    for frac, color in zip(fracs, colors):
        length = C * frac - gap
        dash = f"{length:.2f} {C - length:.2f}"
        segs += (
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-dasharray="{dash}" stroke-dashoffset="{-offset:.2f}" stroke-linecap="butt"/>'
        )
        offset += C * frac
    svg = (
        f'<svg viewBox="0 0 600 600" font-family="Noto Sans SC, Microsoft YaHei, sans-serif">'
        f'<g transform="rotate(-90 {cx} {cy})">{segs}</g></svg>'
    )
    rows = "".join(
        f'<div class="dl-row"><span class="dl-dot" style="background:{c}"></span><div class="dl-main">'
        f'<b>{name}</b><p>{desc}</p></div><span class="dl-count" style="color:{c}">{count}</span></div>'
        for name, count, desc, c in d["rows"]
    )
    content = (
        f'<div class="donut-wrap"><div class="donut">{svg}<div class="donut-center"><b>{d["center"][0]}</b>'
        f'<span>{d["center"][1]}</span></div></div><div class="donut-legend">{rows}'
        f'<div class="dl-summary"><div class="dl-summary-head"><b>{d["summary_title"]}</b><span>15</span></div>'
        f'<div class="dl-bar"><i style="width:20%;background:#0b6f71"></i><i style="width:73.33%;background:#9a5200"></i>'
        f'<i style="width:6.67%;background:#52657a"></i></div><p>{d["summary_text"]}</p></div>'
        f'<div class="dl-note">{d["note"]}</div></div></div>'
    )
    return d["kicker"], d["title"], d["sub"], content, DONUT_CSS, d["footer"]


CHARTS = {
    "decision": decision,
    "compare": compare,
    "quadrant": quadrant,
    "chat": chat,
    "timeline": timeline,
    "donut": donut,
}



def find_chrome() -> str:
    path = os.environ.get("CHROME")
    if path:
        return path
    for exe in ("chrome", "google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(exe)
        if found:
            return found
    for candidate in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ):
        if Path(candidate).exists():
            return candidate
    raise SystemExit("Chrome not found; set CHROME to its executable path")


def render(chrome: str, name: str, lang: str, work: Path) -> None:
    kicker, title, sub, content, extra_css, footer = CHARTS[name](lang)
    html = SHELL.substitute(
        lang="zh-CN" if lang == "zh" else "en",
        base_css=BASE_CSS.replace("__BG__", BG),
        extra_css=extra_css,
        kicker=kicker,
        title=title,
        sub=sub,
        content=content,
        footer_left=footer,
    )
    html_path = work / f"{name}_{lang}.html"
    html_path.write_text(html, encoding="utf-8")
    png_path = work / f"{name}_{lang}.png"
    subprocess.run(
        [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--allow-file-access-from-files",
            "--run-all-compositor-stages-before-draw",
            "--virtual-time-budget=5000",
            "--window-size=1280,720",
            "--force-device-scale-factor=2",
            f"--screenshot={png_path}",
            html_path.as_uri(),
        ],
        check=True,
        capture_output=True,
    )
    out = OUT_DIR / f"{name}-{lang}.webp"
    Image.open(png_path).convert("RGB").save(out, "WEBP", quality=88, method=6)
    print(f"wrote {out.relative_to(OUT_DIR.parent.parent)}")


def main() -> None:
    chrome = find_chrome()
    with tempfile.TemporaryDirectory() as tmp:
        for name in CHARTS:
            for lang in ("zh", "en"):
                render(chrome, name, lang, Path(tmp))


if __name__ == "__main__":
    main()
