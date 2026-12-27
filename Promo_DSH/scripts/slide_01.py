from deck_common import (
    ACID, COBALT, FONT_BODY, FONT_DISPLAY, FONT_MONO, INK, LINE, MIST, MUTED,
    PAPER, SIGNAL_INK, TOTAL, VERMILION, WHITE, new_slide, svg_path,
)


def build():
    s = new_slide(role="cover", bg=PAPER)

    with s.group("masthead", role="footer") as g:
        g.rect(64, 49, 10, 10, fill=COBALT)
        g.text(
            86, 43, 760, "COMMIT MESSAGE ASSISTANT",
            size=18, font=FONT_MONO, color=INK, letter_spacing=1.8,
        )
        g.text(
            1216, 43, 346, "PROMO EDITION  /  v1.2.0",
            size=18, font=FONT_MONO, color=MUTED, align="end", letter_spacing=1.0,
        )

    # Editorial headline: one dominant voice, with a single vermilion punctuation mark.
    with s.group("hero-title") as g:
        g.text(62, 143, 760, "提交之前，", size=93, font=FONT_DISPLAY, weight="bold", color=INK, leading=1.08)
        g.text(62, 248, 760, "先让改动", size=93, font=FONT_DISPLAY, weight="bold", color=INK, leading=1.08)
        g.text(
            62, 353, 760,
            spans=[
                ("说清楚", {"font": FONT_DISPLAY, "weight": "bold", "color": INK}),
                ("。", {"font": FONT_DISPLAY, "weight": "bold", "color": VERMILION}),
            ],
            size=93, leading=1.08,
        )

    with s.group("hero-deck") as g:
        g.line(64, 526, 132, 526, stroke=COBALT, stroke_width=4)
        g.text(
            64, 548, 500, "COMMIT MESSAGE ASSISTANT",
            size=18, font=FONT_MONO, color=COBALT, letter_spacing=1.1,
        )
        g.text(
            64, 580, 640,
            "为每个改动文件写好可粘贴的提交信息，\n再告诉你：哪些改动本该一起提交。",
            size=25, font=FONT_BODY, color=INK, leading=1.6,
        )

    # Cover sculpture: a typographic stack moving from raw diff strips to one cobalt message.
    with s.group("hero-sculpture") as g:
        g.circle(1036, 373, 228, fill=MIST)
        g.ring(1036, 373, 250, 249, fill=LINE, opacity=0.9)
        with g.subgroup("redline-stack", rotate=-7, pivot=(1030, 390)) as art:
            art.rect(856, 205, 338, 52, fill=PAPER, stroke=INK, stroke_width=1.2)
            art.text(
                876, 219, 304,
                spans=[
                    ("−  ", {"fill": SIGNAL_INK, "weight": "bold"}),
                    ('if (error) return null', {"fill": MUTED}),
                ],
                size=18, font=FONT_MONO,
            )

            art.rect(832, 276, 420, 60, fill=VERMILION)
            art.text(
                854, 293, 368,
                spans=[
                    ("+  ", {"fill": INK, "weight": "bold"}),
                    ("2015.json  …  2024.json  × 10", {"fill": INK}),
                ],
                size=18, font=FONT_MONO,
            )

            art.rect(792, 354, 512, 114, fill=COBALT)
            art.text(
                822, 372, 420, "COMMIT MESSAGE",
                size=18, font=FONT_MONO, color=WHITE, letter_spacing=1.1, opacity=0.8,
            )
            art.text(
                820, 399, 460,
                spans=[
                    ("feat(auth): ", {"font": FONT_MONO, "weight": "bold", "fill": WHITE}),
                    ("增加邮箱登录", {"font": FONT_BODY, "weight": "bold", "fill": WHITE}),
                ],
                size=28,
            )
            art.rect(1222, 370, 44, 44, fill=ACID)
            art.text(
                1235, 373, 24, "+", size=28, font=FONT_MONO, color=INK, weight="bold",
            )

            art.rect(870, 483, 412, 42, fill=ACID, stroke=INK, stroke_width=1.1)
            art.text(
                890, 493, 376, "SIMILAR_GROUP  ×10  →  ONE MESSAGE",
                size=18, font=FONT_MONO, color=INK, letter_spacing=0.15,
            )

        g.text(
            1216, 618, 360, "FROM REDLINE TO A SINGLE LINE",
            size=18, font=FONT_MONO, color=MUTED, letter_spacing=0.5, align="end",
        )

    with s.group("cover-folio", role="footer") as g:
        g.line(64, 676, 1216, 676, stroke=LINE, stroke_width=1)
        g.text(
            64, 688, 780,
            "READ-ONLY BY DEFAULT  ·  COMMITS ONLY AFTER APPROVAL  ·  NEVER PUSHES",
            size=15, font=FONT_MONO, color=MUTED, letter_spacing=0.6,
        )
        g.text(
            1216, 688, 100, f"01 / {TOTAL:02d}",
            size=15, font=FONT_MONO, color=INK, align="end", letter_spacing=0.6,
        )

    return s.save(svg_path("01_cover.svg"))
