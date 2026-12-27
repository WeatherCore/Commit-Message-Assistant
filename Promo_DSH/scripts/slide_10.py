from deck_common import (
    ACID, BODY, COBALT, FONT_BODY, FONT_DISPLAY, FONT_MONO, INK, LINE, MIST,
    MUTED, PAPER, SIGNAL_INK, WHITE, eyebrow, folio, new_slide, svg_path,
)


def build():
    s = new_slide(bg=PAPER)
    eyebrow(s, "08", "SPEAK YOUR STYLE")

    with s.group("convention-heading") as g:
        g.text(62, 92, 700, "默认很讲究，\n切换只要一句话。", size=53, font=FONT_DISPLAY, weight="bold", color=INK, leading=1.22)
        g.text(
            792, 112, 424,
            "默认：type 英文 + 中文 subject。\n说一句「用英文」或「自由格式」，\n就能换到你的团队习惯。",
            size=21, font=FONT_BODY, color=MUTED, leading=1.68,
        )

    # Typographic index of the eleven Conventional Commit types.
    types = [
        ("feat", "新功能"), ("fix", "修 bug"), ("docs", "文档"), ("style", "格式"),
        ("refactor", "重构"), ("perf", "性能"), ("test", "测试"), ("build", "构建 / 依赖"),
        ("ci", "CI 配置"), ("chore", "杂务"), ("revert", "回滚"),
    ]
    with s.group("type-index") as g:
        g.text(64, 252, 700, "CONVENTIONAL COMMIT TYPES  /  11", size=15, font=FONT_MONO, color=COBALT, weight="bold", letter_spacing=1.0)
        grid_x = 64
        col_w = 166
        gap = 16
        row_top = 286
        for r in range(3):
            top = row_top + r * 74
            g.line(grid_x, top, 742, top, stroke=LINE, stroke_width=1.1)
            for c in range(4):
                idx = r * 4 + c
                if idx >= len(types):
                    continue
                name, meaning = types[idx]
                x = grid_x + c * (col_w + gap)
                color = COBALT if name == "feat" else INK
                g.text(x, top + 9, col_w, name, size=27, font=FONT_MONO, color=color, weight="bold", letter_spacing=-0.4)
                g.text(x, top + 43, col_w, meaning, size=16.5, font=FONT_BODY, color=MUTED)
        g.line(grid_x, row_top + 3 * 74, 742, row_top + 3 * 74, stroke=LINE, stroke_width=1.1)

        g.text(
            64, 526, 700,
            "scope 只在能从目录结构可靠推断时出现；拿不准，就省略。\n默认不写 body——多变更收进 subject，细节放独立理由。",
            size=19, font=FONT_BODY, color=BODY, leading=1.64,
        )

    # Cobalt syntax card: a manifesto, not a generic UI card.
    with s.group("syntax-card") as g:
        g.rect(792, 244, 424, 370, fill=COBALT)
        g.text(824, 268, 360, "DEFAULT SYNTAX", size=15, font=FONT_MONO, color=WHITE, letter_spacing=1.5, opacity=0.8)
        g.text(822, 304, 366, "feat(auth):", size=44, font=FONT_MONO, color=WHITE, weight="bold", letter_spacing=-0.5)
        g.text(822, 370, 366, "增加邮箱登录", size=40, font=FONT_BODY, color=WHITE, weight="bold")
        g.line(824, 446, 1184, 446, stroke=WHITE, stroke_width=1, opacity=0.4)
        for i, (key, label) in enumerate([
            ("type", "英文小写"),
            ("scope", "可靠推断才带"),
            ("subject", "中文短句"),
        ]):
            yy = 466 + i * 40
            g.text(824, yy, 98, key, size=16.5, font=FONT_MONO, color=ACID, weight="bold")
            g.text(926, yy - 1, 240, label, size=18.5, font=FONT_BODY, color=WHITE)

    folio(s, 10)
    return s.save(svg_path("10_conventions.svg"))
