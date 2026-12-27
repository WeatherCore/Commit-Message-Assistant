from deck_common import (
    COBALT, FONT_BODY, FONT_DISPLAY, FONT_MONO, INK, LINE, MUTED,
    PAPER, SIGNAL_INK, TOTAL, VERMILION, WHITE, new_slide, svg_path,
)


def build():
    s = new_slide(bg=VERMILION)

    with s.group("eyebrow-orange", role="footer") as g:
        g.text(64, 43, 50, "00", size=17, font=FONT_MONO, color=INK, letter_spacing=1.3)
        g.line(108, 56, 142, 56, stroke=INK, stroke_width=1.2)
        g.text(154, 43, 760, "THE LAST MILE", size=17, font=FONT_MONO, color=INK, letter_spacing=1.0)
        g.text(1216, 43, 348, "23:47  /  STILL UNCOMMITTED", size=17, font=FONT_MONO, color=INK, align="end", letter_spacing=0.5)

    with s.group("tension-title") as g:
        g.text(62, 142, 650, "代码写完了，", size=82, font=FONT_DISPLAY, weight="bold", color=INK, leading=1.08)
        g.text(62, 240, 650, "最难的一行", size=82, font=FONT_DISPLAY, weight="bold", color=INK, leading=1.08)
        g.text(62, 338, 650, "才刚开始。", size=82, font=FONT_DISPLAY, weight="bold", color=INK, leading=1.08)

    with s.group("tension-copy") as g:
        g.rect(64, 487, 12, 12, fill=INK)
        g.text(
            64, 514, 610,
            "改了什么、为什么改、哪些该一起提交——\n全压在这一条 commit message 里。",
            size=24, font=FONT_BODY, color=INK, leading=1.62,
        )
        g.text(
            64, 618, 560, "SOUND FAMILIAR?",
            size=16, font=FONT_MONO, color=INK, letter_spacing=1.9,
        )

    # A tilted commit draft: the blank is the focal point.
    with s.group("draft-window") as g:
        with g.subgroup("draft-tilt", rotate=2.4, pivot=(980, 347)) as w:
            w.rect(742, 180, 474, 334, fill=PAPER, stroke=INK, stroke_width=2)
            w.line(742, 232, 1216, 232, stroke=INK, stroke_width=1.2)
            w.text(770, 197, 250, "DRAFT / message.txt", size=15.5, font=FONT_MONO, color=INK, letter_spacing=0.2)
            w.text(1188, 197, 142, "UNSAVED", size=15, font=FONT_MONO, color=SIGNAL_INK, align="end", letter_spacing=1.0)

            w.text(770, 252, 360, "已经试过：", size=17, font=FONT_BODY, color=MUTED, letter_spacing=0.4)

            w.text(770, 286, 384, "×  update: 改了点东西", size=22, font=FONT_BODY, color=MUTED)
            w.text(770, 324, 384, "×  fix: 修复问题", size=22, font=FONT_BODY, color=MUTED)

            w.line(770, 372, 1188, 372, stroke=LINE, stroke_width=1.1, dash="dash")
            w.text(770, 389, 360, "真正该写的：", size=17, font=FONT_BODY, color=COBALT, weight="bold", letter_spacing=0.4)
            w.text(768, 426, 360, "feat(auth):", size=35, font=FONT_MONO, color=COBALT, weight="bold")
            w.text(771, 472, 360, "写什么？", size=30, font=FONT_BODY, color=INK, weight="bold")
            w.rect(904, 476, 11, 32, fill=VERMILION)

    with s.group("hook-folio", role="footer") as g:
        g.line(64, 676, 1216, 676, stroke=INK, stroke_width=1, opacity=0.45)
        g.text(
            64, 688, 760, "THE PROBLEM IS NOT THE CODE. IT IS THE SENTENCE AFTER IT.",
            size=15, font=FONT_MONO, color=INK, letter_spacing=0.55,
        )
        g.text(
            1216, 688, 100, f"02 / {TOTAL:02d}",
            size=15, font=FONT_MONO, color=INK, align="end", letter_spacing=0.6,
        )

    return s.save(svg_path("02_hook.svg"))
