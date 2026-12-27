from deck_common import (
    ACID, COBALT, FONT_BODY, FONT_DISPLAY, FONT_MONO, INK, new_slide, svg_path,
)


def build():
    s = new_slide(role="section", bg=ACID)

    with s.group("interlude-kicker", role="footer") as g:
        g.text(96, 51, 420, "INTERLUDE  /  07", size=17, font=FONT_MONO, color=INK, letter_spacing=1.2)
        g.text(1184, 51, 408, "A NOTE ON CRAFT", size=17, font=FONT_MONO, color=INK, align="end", letter_spacing=1.2)
        g.rect(96, 118, 70, 6, fill=COBALT)

    with s.group("interlude-quote") as g:
        g.text(
            92, 146, 1094,
            "一条好 message，\n应该让未来的你，\n少读一遍 diff。",
            size=76, font=FONT_DISPLAY, weight="bold", color=INK, leading=1.32,
        )

    with s.group("interlude-signoff") as g:
        g.line(96, 566, 1184, 566, stroke=INK, stroke_width=1, opacity=0.42)
        g.text(96, 586, 700, "写给每一个认真对待提交的人。", size=23, font=FONT_BODY, color=INK, weight="bold")
        g.text(1184, 589, 300, "LESS NOISE. MORE INTENT.", size=17, font=FONT_MONO, color=INK, align="end", letter_spacing=1.1)
        g.text(1184, 680, 128, "09 / 13", size=15, font=FONT_MONO, color=INK, align="end", letter_spacing=0.6)

    return s.save(svg_path("09_interlude.svg"))
