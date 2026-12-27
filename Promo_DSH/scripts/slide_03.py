from deck_common import (
    BODY, COBALT, FONT_BODY, FONT_DISPLAY, FONT_MONO, INK, LINE, MIST, MUTED,
    PAPER, SIGNAL_INK, VERMILION, WHITE, eyebrow, folio, new_slide, svg_path,
)


def build():
    s = new_slide(bg=PAPER)
    eyebrow(s, "01", "THE PRODUCT")

    with s.group("product-claim") as g:
        g.text(
            62, 112, 480, "把「该怎么写」\n摆好。",
            size=57, font=FONT_DISPLAY, weight="bold", color=INK, leading=1.22,
        )
        g.line(64, 296, 128, 296, stroke=COBALT, stroke_width=4)
        g.text(
            64, 320, 404,
            "每个改动文件，\n一条可粘贴的 message，\n外加一行只给你看的理由。",
            size=22, font=FONT_BODY, color=BODY, leading=1.72,
        )
        g.text(
            64, 470, 404,
            "默认只读。只有你明确审批并点名目标，\n它才会代你 add + commit。",
            size=19, font=FONT_BODY, color=MUTED, leading=1.68,
        )
        g.text(
            64, 586, 416,
            "CONVENTIONAL COMMITS  /  11 TYPES  /  3 种规范",
            size=14, font=FONT_MONO, color=COBALT, letter_spacing=0.55,
        )

    # A crisp output specimen: message is the hero, reason sits in a quieter voice.
    with s.group("specimen-sheet") as g:
        g.rect(506, 108, 710, 522, fill=WHITE, stroke=LINE, stroke_width=1.2)
        g.rect(506, 108, 710, 8, fill=COBALT)

        g.text(538, 138, 440, "EXAMPLE OUTPUT  /  逐文件清单", size=17, font=FONT_BODY, color=COBALT, weight="bold", letter_spacing=0.3)
        g.rect(1034, 136, 154, 30, fill=COBALT)
        g.text_box((1034, 136, 154, 30), "可粘贴 message", align="center", valign="middle", size=17, font=FONT_BODY, color=WHITE, weight="bold")

        g.line(538, 178, 1184, 178, stroke=LINE, stroke_width=1.1)
        g.text(538, 196, 620, "###  src/auth/login_service.py", size=17.5, font=FONT_MONO, color=MUTED, letter_spacing=0.2)

        g.rect(522, 232, 678, 68, fill=MIST)
        g.text_box(
            (540, 232, 642, 68), spans=[
                ("feat(auth): ", {"font": FONT_MONO, "weight": "bold", "fill": COBALT}),
                ("细化登录失败错误码", {"font": FONT_BODY, "weight": "bold", "fill": INK}),
            ],
            align="start", valign="middle", size=31,
        )

        g.text(538, 329, 380, "理由  /  不进入 commit", size=17, font=FONT_BODY, color=SIGNAL_INK, weight="bold", letter_spacing=0.3)
        g.text(
            538, 357, 644,
            "把登录失败的错误信息拆成「账号不存在 / 密码错 / 已锁定」三种，前端可据此做针对性提示。",
            size=21.5, font=FONT_BODY, color=BODY, italic=True, leading=1.68,
        )

        g.line(538, 472, 1184, 472, stroke=LINE, stroke_width=1.1)
        g.text(538, 492, 240, "PASTE", size=17, font=FONT_MONO, color=COBALT, letter_spacing=1.0)
        g.text(538, 520, 300, "复制 message 这一行", size=19.5, font=FONT_BODY, color=INK, weight="bold")
        g.text(538, 553, 300, "贴进 git commit -m", size=17, font=FONT_MONO, color=MUTED)

        g.line(840, 492, 840, 584, stroke=LINE, stroke_width=1.1)
        g.text(870, 492, 300, "KEEP FOR YOURSELF", size=17, font=FONT_MONO, color=SIGNAL_INK, letter_spacing=0.7)
        g.text(870, 520, 314, "理由只帮你判断", size=19.5, font=FONT_BODY, color=INK, weight="bold")
        g.text(870, 553, 314, "供复核与微调，不粘进 commit", size=17, font=FONT_BODY, color=MUTED)

        g.rect(1152, 596, 32, 10, fill=VERMILION)
        g.text(1140, 590, 38, "→", size=22, font=FONT_MONO, color=INK, align="end")

    folio(s, 3)
    return s.save(svg_path("03_promise.svg"))
