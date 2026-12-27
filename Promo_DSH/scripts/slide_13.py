from deck_common import (
    ACID, COBALT, FONT_BODY, FONT_DISPLAY, FONT_MONO, INK, PAPER, REPO_URL,
    TOTAL, WHITE, new_slide, svg_path,
)


def build():
    s = new_slide(role="closing", bg=COBALT)

    with s.group("closing-top", role="footer") as g:
        g.rect(80, 43, 10, 10, fill=ACID)
        g.text(102, 38, 720, "COMMIT MESSAGE ASSISTANT  /  v1.2.0", size=16, font=FONT_MONO, color=WHITE, letter_spacing=1.6, opacity=0.9)
        g.text(1200, 38, 360, "THE NEXT COMMIT IS YOURS", size=15, font=FONT_MONO, color=WHITE, align="end", letter_spacing=1.4, opacity=0.82)

    with s.group("closing-claim") as g:
        g.rect(80, 112, 72, 6, fill=ACID)
        g.text(78, 142, 1120, "下一次 commit，", size=82, font=FONT_DISPLAY, weight="bold", color=WHITE, leading=1.12)
        g.text(
            78, 248, 1120,
            spans=[
                ("让信息", {"fill": WHITE}),
                ("配得上", {"fill": ACID}),
                ("改动。", {"fill": WHITE}),
            ],
            size=82, font=FONT_DISPLAY, weight="bold", leading=1.12,
        )

    with s.group("closing-copy") as g:
        g.text(80, 388, 900, "你只管改代码，提交信息交给它。", size=27, font=FONT_BODY, color=WHITE, weight="bold")
        g.line(80, 452, 1200, 452, stroke=WHITE, stroke_width=1, opacity=0.32)

    with s.group("repo-cta", href=REPO_URL, alt="Open the Commit Message Assistant GitHub repository") as g:
        g.rect(80, 486, 716, 74, fill=ACID)
        g.text(108, 507, 550, "github.com/WeatherCore/Commit-Message-Assistant", size=20, font=FONT_MONO, color=INK, weight="bold")
        g.text(756, 503, 28, "↗", size=26, font=FONT_BODY, color=INK, weight="bold", align="end")

    with s.group("closing-invite") as g:
        g.text(836, 488, 364, "给个 Star，或转给总在纠结\n提交信息的同事。", size=22, font=FONT_BODY, color=WHITE, leading=1.62)
        g.text(836, 568, 364, "INSTALL  /  TRIGGER  /  PASTE", size=14.5, font=FONT_MONO, color=ACID, letter_spacing=1.0)

    with s.group("closing-folio", role="footer") as g:
        g.line(80, 650, 1200, 650, stroke=WHITE, stroke_width=1, opacity=0.3)
        g.text(80, 664, 700, "READ-ONLY BY DEFAULT  ·  NEVER PUSHES", size=15, font=FONT_MONO, color=WHITE, letter_spacing=0.8, opacity=0.82)
        g.text(1200, 664, 100, f"13 / {TOTAL:02d}", size=15, font=FONT_MONO, color=WHITE, align="end", letter_spacing=0.6, opacity=0.9)

    return s.save(svg_path("13_closing.svg"))
