from deck_common import (
    ACID, BODY, COBALT, FONT_BODY, FONT_DISPLAY, FONT_MONO, INK, MIST, MUTED,
    PAPER, SIGNAL_INK, VERMILION, WHITE, eyebrow, folio, new_slide, svg_path,
)


def build():
    s = new_slide(bg=MIST)
    eyebrow(s, "06", "THE SAFETY CONTRACT")

    with s.group("safety-claim") as g:
        g.text(62, 88, 540, "默认只读。\n提交权，\n始终在你手里。", size=60, font=FONT_DISPLAY, weight="bold", color=INK, leading=1.2)
        g.text(
            64, 362, 476,
            "采集只调用只读 Git 命令。\n想让它代提交，必须同时递上两把钥匙。",
            size=21.5, font=FONT_BODY, color=BODY, leading=1.68,
        )
        g.line(64, 476, 126, 476, stroke=SIGNAL_INK, stroke_width=4)
        g.text(64, 495, 490, "缺任一件：不猜、不写、回清单问你。", size=20, font=FONT_BODY, color=SIGNAL_INK, weight="bold")
        g.text(
            64, 542, 480,
            "脚本只认 --approve + 点名目标；\n口头说「直接提交」不算审批。",
            size=18.5, font=FONT_BODY, color=MUTED, leading=1.64,
        )

    # Two keys, converging on the one executable guard.
    with s.group("approval-keys") as g:
        for i, (yy, title, example) in enumerate([
            (164, "明确审批语义", "“已仔细审批，帮我提交”"),
            (270, "明确目标", "组号  /  文件路径  /  全部"),
        ], 1):
            g.rect(608, yy, 258, 88, fill=PAPER, stroke=INK, stroke_width=1.4)
            g.text(626, yy + 8, 100, f"KEY 0{i}", size=17, font=FONT_MONO, color=SIGNAL_INK, weight="bold", letter_spacing=0.5)
            g.text(626, yy + 31, 224, title, size=21, font=FONT_BODY, color=INK, weight="bold")
            g.text(626, yy + 59, 232, example, size=17, font=FONT_BODY, color=MUTED)
            g.line(866, yy + 44, 896, yy + 44, stroke=COBALT, stroke_width=2.4, marker_end="arrow")

    with s.group("guarded-script") as g:
        g.rect(896, 160, 320, 248, fill=COBALT)
        g.text(920, 177, 272, "ONLY THROUGH THIS SCRIPT", size=17, font=FONT_MONO, color=WHITE, letter_spacing=0.3, opacity=0.82)
        g.text(920, 204, 272, "apply_commits.py", size=24.5, font=FONT_MONO, color=WHITE, weight="bold")
        g.text(920, 240, 272, "--approve", size=17, font=FONT_MONO, color=ACID, weight="bold")
        g.line(920, 270, 1192, 270, stroke=WHITE, stroke_width=1, opacity=0.38)

        checks = [
            ("只 add 显式路径", 284),
            ("暂存集 == 授权集", 322),
            ("失败即停，不重试", 360),
        ]
        for label, yy in checks:
            g.rect(920, yy + 5, 13, 13, fill=ACID)
            g.text(944, yy, 250, label, size=19, font=FONT_BODY, color=WHITE, weight="bold")
        g.text(920, 386, 272, "MISMATCH  →  ABORT", size=17, font=FONT_MONO, color=ACID, weight="bold", letter_spacing=0.3)

    with s.group("safety-outcomes") as g:
        g.line(1056, 408, 1056, 441, stroke=COBALT, stroke_width=2.4)
        g.polygon([(1056, 451), (1049, 439), (1063, 439)], fill=COBALT)

        g.rect(608, 452, 258, 86, fill=VERMILION)
        g.text(624, 463, 226, "永久禁止", size=17.5, font=FONT_BODY, color=INK, weight="bold")
        g.text(624, 488, 232, "push · tag · amend", size=20, font=FONT_MONO, color=INK, weight="bold")
        g.text(624, 516, 230, "NO --no-verify / reset", size=17, font=FONT_MONO, color=INK)

        g.rect(896, 452, 320, 86, fill=PAPER, stroke=INK, stroke_width=1.4)
        g.text(916, 462, 286, "BOTH CHECKS MUST PASS", size=17, font=FONT_MONO, color=COBALT, weight="bold", letter_spacing=0.2)
        g.text(916, 485, 286, "本地 add + commit", size=24, font=FONT_BODY, color=INK, weight="bold")
        g.text(916, 516, 292, "逐组报告 hash 与剩余文件数", size=17, font=FONT_BODY, color=MUTED)

        g.text(
            608, 566, 608,
            spans=[
                ("暂存区混入授权集之外的改动：", {"fill": BODY}),
                ("立即 ABORT", {"fill": SIGNAL_INK, "weight": "bold"}),
                ("，不代 reset。", {"fill": BODY}),
            ],
            size=18, font=FONT_BODY,
        )

    folio(s, 8, muted="#4C556B", line="#C1C8DA")
    return s.save(svg_path("08_safety.svg"))
