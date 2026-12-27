from deck_common import (
    BODY, COBALT, FONT_BODY, FONT_DISPLAY, FONT_MONO, INK, LINE, MIST, MUTED,
    PAPER, SIGNAL_INK, WHITE, eyebrow, folio, new_slide, svg_path,
)


def build():
    s = new_slide(bg=PAPER)
    eyebrow(s, "09", "THREE SMALL MOVES")

    with s.group("start-heading") as g:
        g.text(62, 94, 660, "三句话，\n把它放进日常。", size=54, font=FONT_DISPLAY, weight="bold", color=INK, leading=1.22)
        g.text(
            786, 114, 430,
            "不用改工作流。\n下一次 git commit 前，\n多问它一句。",
            size=21, font=FONT_BODY, color=MUTED, leading=1.68,
        )

    with s.group("start-guides") as g:
        g.line(468, 252, 468, 626, stroke=LINE, stroke_width=1)
        g.line(836, 252, 836, 626, stroke=LINE, stroke_width=1)

    # 01 — install: a compact command slab instead of a generic card.
    with s.group("move-install") as g:
        g.text(64, 248, 380, "01  /  INSTALL", size=18, font=FONT_MONO, color=COBALT, weight="bold", letter_spacing=0.8)
        g.text(64, 282, 390, "“帮我安装这个 skill。”", size=27, font=FONT_BODY, color=INK, weight="bold")
        g.text(64, 330, 372, "把仓库地址一起发给 Agent：", size=18.5, font=FONT_BODY, color=MUTED)
        g.rect(64, 366, 384, 122, fill=MIST)
        g.rect(64, 366, 5, 122, fill=COBALT)
        g.text(86, 380, 342, "帮我安装这个 skill：", size=17.5, font=FONT_BODY, color=INK, weight="bold")
        g.text(
            86, 415, 342,
            "https://github.com/WeatherCore/\nCommit-Message-Assistant",
            size=18, font=FONT_MONO, color=COBALT, weight="bold", leading=1.75,
        )
        g.text(
            64, 514, 380,
            "运行时（README 列举）：\nClaude Code / Codex / Cursor /\nOpenClaw / Gemini CLI 等。",
            size=18, font=FONT_BODY, color=MUTED, leading=1.55,
        )

    # 02 — trigger: synonyms set as editorial specimen lines.
    with s.group("move-trigger") as g:
        g.text(492, 248, 320, "02  /  TRIGGER", size=18, font=FONT_MONO, color=COBALT, weight="bold", letter_spacing=0.8)
        g.text(492, 282, 330, "“帮我写提交信息。”", size=27, font=FONT_BODY, color=INK, weight="bold")
        g.text(492, 330, 324, "在任意有未提交改动的 Git 仓库里，直接说。", size=18.5, font=FONT_BODY, color=MUTED)
        g.line(492, 382, 816, 382, stroke=LINE, stroke_width=1)
        g.text(492, 394, 320, "等价说法都认", size=18, font=FONT_BODY, color=MUTED, weight="bold", letter_spacing=0.3)
        g.text(492, 424, 328, "commit message", size=21, font=FONT_MONO, color=COBALT, weight="bold")
        g.text(
            492, 456, 328, "这些改动怎么写提交\n帮我生成提交备注",
            size=20.5, font=FONT_BODY, color=INK, leading=1.56,
        )
        g.text(492, 536, 328, "也可以直接调用", size=18, font=FONT_BODY, color=MUTED)
        g.text(492, 561, 328, "/commit-message-assistant", size=18, font=FONT_MONO, color=SIGNAL_INK, weight="bold")

    # 03 — decide: two forks, with the human boundary made explicit.
    with s.group("move-decide") as g:
        g.text(860, 248, 350, "03  /  DECIDE", size=18, font=FONT_MONO, color=SIGNAL_INK, weight="bold", letter_spacing=0.8)
        g.text(860, 282, 356, "“复制，或审批。”", size=27, font=FONT_BODY, color=INK, weight="bold")
        g.text(860, 330, 350, "默认拿到清单；提交与否，仍由你决定。", size=18.5, font=FONT_BODY, color=MUTED)

        g.line(860, 382, 1216, 382, stroke=LINE, stroke_width=1)
        g.text(860, 396, 300, "DEFAULT  /  默认", size=18, font=FONT_MONO, color=COBALT, weight="bold", letter_spacing=0.2)
        g.text(860, 426, 350, "复制 message", size=22, font=FONT_BODY, color=INK, weight="bold")
        g.text(860, 460, 346, "手动 commit；理由只作参考。", size=17.5, font=FONT_BODY, color=MUTED)

        g.line(860, 500, 1216, 500, stroke=LINE, stroke_width=1)
        g.text(860, 514, 320, "OPTIONAL  /  可选", size=18, font=FONT_MONO, color=SIGNAL_INK, weight="bold", letter_spacing=0.2)
        g.text(860, 544, 356, "明确审批 + 点名目标", size=22, font=FONT_BODY, color=INK, weight="bold")
        g.text(860, 578, 350, "才经 apply_commits.py 本地提交。", size=17.5, font=FONT_BODY, color=MUTED)

    folio(s, 11)
    return s.save(svg_path("11_start.svg"))
