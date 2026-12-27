from deck_common import (
    BODY, COBALT, FONT_BODY, FONT_DISPLAY, FONT_MONO, INK, LINE, MUTED,
    PAPER, SIGNAL_INK, WHITE, eyebrow, folio, new_slide, svg_path,
)


def build():
    s = new_slide(bg=WHITE)
    eyebrow(s, "10", "EVIDENCE")

    with s.group("evidence-heading") as g:
        g.text(62, 94, 680, "把承诺，\n写进自检里。", size=54, font=FONT_DISPLAY, weight="bold", color=INK, leading=1.22)
        g.text(
            786, 114, 432,
            "不是只靠一句「请放心」。\n采集、聚合、边界、只读性、提交安全，\n都被转成可复跑的断言。",
            size=21, font=FONT_BODY, color=MUTED, leading=1.68,
        )

    with s.group("coverage-numbers") as g:
        g.text(64, 266, 430, "SELFTEST  /  COVERAGE", size=18, font=FONT_MONO, color=COBALT, weight="bold", letter_spacing=0.6)
        g.text(58, 294, 210, "09", size=132, font=FONT_MONO, color=COBALT, weight="bold", leading=1.0)
        g.text(64, 466, 200, "类场景", size=19, font=FONT_BODY, color=INK, weight="bold")
        g.line(278, 310, 278, 466, stroke=LINE, stroke_width=1.2)
        g.text(304, 294, 240, "45", size=132, font=FONT_MONO, color=INK, weight="bold", leading=1.0)
        g.text(310, 466, 220, "项断言", size=19, font=FONT_BODY, color=INK, weight="bold")

        g.text(
            64, 526, 516,
            "从改动类型到审批失败路径，\n把「不会乱动仓库」写成可核对的检查。",
            size=21, font=FONT_BODY, color=BODY, leading=1.66,
        )
        g.text(
            64, 616, 540,
            "自检：tests/selftest.sh · 需 bash / Git Bash",
            size=18, font=FONT_BODY, color=MUTED,
        )

    rows = [
        ("01", "改动类型，五种都进用例",
         "新增 / 修改 / 删除 / 改名 / 合并冲突，逐项断言。"),
        ("02", "聚合要准，也要敢于不聚合",
         "该聚合的聚合；不该聚合的不聚合；离群成员转详列。"),
        ("03", "只读性，用前后状态说话",
         "运行前后 git status 一致，采集不写仓库。"),
        ("04", "提交安全，失败路径也要测",
         "无审批或未点名即拒绝；未授权暂存、hook 失败即停。"),
    ]
    with s.group("assertion-ledger") as g:
        g.text(624, 222, 560, "ASSERTION LEDGER  /  覆盖范围", size=18, font=FONT_BODY, color=COBALT, weight="bold", letter_spacing=0.4)
        for i, (num, title, detail) in enumerate(rows):
            top = 258 + i * 88
            g.line(624, top, 1216, top, stroke=LINE, stroke_width=1.1)
            g.text(624, top + 13, 42, num, size=18, font=FONT_MONO, color=COBALT, weight="bold")
            g.text(676, top + 10, 536, title, size=21, font=FONT_BODY, color=INK, weight="bold")
            g.text(676, top + 45, 540, detail, size=18, font=FONT_BODY, color=BODY)
        g.line(624, 258 + 4 * 88, 1216, 258 + 4 * 88, stroke=LINE, stroke_width=1.1)

    folio(s, 12)
    return s.save(svg_path("12_selftest.svg"))
