from deck_common import (
    BODY, COBALT, FONT_BODY, FONT_DISPLAY, FONT_MONO, INK, LINE, MIST, MUTED,
    PAPER, SIGNAL_INK, VERMILION, WHITE, eyebrow, folio, new_slide, svg_path,
)


def build():
    s = new_slide(bg=PAPER)
    eyebrow(s, "04", "GROUP BY INTENT")

    with s.group("group-heading") as g:
        g.text(62, 94, 700, "一条提交，\n一个完整的意思。", size=54, font=FONT_DISPLAY, weight="bold", color=INK, leading=1.22)
        g.text(
            786, 114, 430,
            "逐文件 message 之外，\n再给一层提交分组建议。\n同一逻辑变更归一组，独立的不硬凑。",
            size=21, font=FONT_BODY, color=MUTED, leading=1.68,
        )

    # Left ledger: the file-by-file view.
    with s.group("per-file-view") as g:
        g.text(64, 252, 430, "A  /  逐文件视角", size=18, font=FONT_BODY, color=COBALT, weight="bold", letter_spacing=0.4)
        g.text(64, 280, 430, "3 个文件，各自有可粘贴的 message。", size=18.5, font=FONT_BODY, color=MUTED)

        rows = [
            ("src/auth/email_login.py", "feat(auth): 新增邮箱登录校验", COBALT),
            ("src/auth/login_service.py", "fix(auth): 细化登录失败错误码", COBALT),
            ("docs/README.md", "docs: 补充安装说明", MUTED),
        ]
        tops = [306, 394, 482]
        for i, ((path, msg, accent), top) in enumerate(zip(rows, tops)):
            g.line(64, top, 528, top, stroke=LINE, stroke_width=1)
            g.rect(64, top + 22, 8, 8, fill=accent)
            g.text(84, top + 13, 430, path, size=18, font=FONT_MONO, color=accent, weight="bold")
            g.text(84, top + 42, 438, msg, size=20.5, font=FONT_BODY, color=INK, weight="bold")
        g.line(64, 570, 528, 570, stroke=LINE, stroke_width=1)

    # A quiet vertical seam and one directional mark.
    with s.group("group-seam") as g:
        g.line(564, 252, 564, 602, stroke=LINE, stroke_width=1)
        g.rect(553, 368, 22, 34, fill=PAPER)
        g.text(564, 370, 24, "→", size=24, font=FONT_MONO, color=COBALT, weight="bold", align="center")

    # Right: one suggested merge, then explicit restraint on the independent file.
    with s.group("suggestion-view") as g:
        g.text(604, 252, 560, "B  /  建议提交  1 组", size=18, font=FONT_BODY, color=SIGNAL_INK, weight="bold", letter_spacing=0.4)
        g.text(604, 274, 100, "01", size=60, font=FONT_MONO, color=SIGNAL_INK, weight="bold", leading=1.0)
        g.text(710, 274, 470, "同一逻辑变更", size=18, font=FONT_BODY, color=SIGNAL_INK, weight="bold", letter_spacing=0.3)
        g.text(710, 297, 480, "新增邮箱登录", size=28, font=FONT_BODY, color=INK, weight="bold")
        g.text(710, 336, 490, "email_login.py  +  login_service.py", size=18, font=FONT_MONO, color=COBALT, weight="bold")

        g.rect(710, 372, 506, 116, fill=MIST)
        g.rect(710, 372, 5, 116, fill=COBALT)
        g.text(730, 384, 440, "可合并为一次提交（示例）", size=18, font=FONT_BODY, color=COBALT, weight="bold", letter_spacing=0.2)
        g.text(
            730, 411, 468,
            "feat(auth): 新增邮箱登录后端校验，login_service 接入邮箱通道",
            size=19.5, font=FONT_BODY, color=INK, weight="bold", leading=1.56,
        )

        g.line(710, 512, 1216, 512, stroke=LINE, stroke_width=1)
        g.text(710, 529, 480, "不进建议：不做第 2 组硬凑", size=18, font=FONT_BODY, color=SIGNAL_INK, weight="bold", letter_spacing=0.2)
        g.text(
            710, 555, 490,
            "docs/README.md 与其他改动无逻辑关联，\n保持独立提交；单文件不凑数。",
            size=19.5, font=FONT_BODY, color=BODY, leading=1.62,
        )

    with s.group("group-note") as g:
        g.text(
            64, 626, 1152,
            "示例据 examples/sample-output.md 场景 5 整理。提交建议只是参考视图，最终怎么切由你决定。",
            size=18, font=FONT_BODY, color=MUTED,
        )

    folio(s, 6)
    return s.save(svg_path("06_commit_groups.svg"))
