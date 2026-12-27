from deck_common import (
    ACID, BODY, COBALT, FONT_BODY, FONT_DISPLAY, FONT_MONO, INK, LINE, MIST,
    MUTED, PAPER, SIGNAL_INK, VERMILION, WHITE, eyebrow, folio, new_slide, svg_path,
)


def build():
    s = new_slide(bg=PAPER)
    eyebrow(s, "02", "HOW IT WORKS")

    with s.group("workflow-heading") as g:
        g.text(62, 86, 700, "一次触发，\n四步走完。", size=56, font=FONT_DISPLAY, weight="bold", color=INK, leading=1.22)
        g.text(
            786, 126, 430,
            "采集只读，规范常驻。\n先给清单，再谈是否提交。",
            size=22, font=FONT_BODY, color=MUTED, leading=1.68,
        )

    cols = [
        (64, 236, "01", "TRIGGER", COBALT),
        (336, 264, "02", "COLLECT", COBALT),
        (636, 304, "03", "COMPOSE", COBALT),
        (980, 236, "04", "DECIDE", SIGNAL_INK),
    ]

    with s.group("timeline") as g:
        g.line(64, 316, 1216, 316, stroke=LINE, stroke_width=1.2)
        for x, w, num, tag, accent in cols:
            g.text(x, 230, w, num, size=58, font=FONT_MONO, color=INK, letter_spacing=-1.5)
            g.rect(x, 311, 38, 10, fill=accent)
            g.text(x, 334, w, tag, size=17, font=FONT_MONO, color=accent, letter_spacing=1.2, weight="bold")

    # Step 01 — the trigger as a cobalt verbal chip.
    with s.group("step-trigger") as g:
        g.rect(64, 372, 236, 60, fill=COBALT)
        g.text_box((64, 372, 236, 60), "帮我写提交信息", align="center", valign="middle", size=24, font=FONT_BODY, color=WHITE, weight="bold")
        g.text(64, 500, 236, "在 Git 仓库里，\n有未提交改动时，\n说一句。", size=20, font=FONT_BODY, color=BODY, leading=1.6)

    # Step 02 — a tiny read-only change inventory.
    with s.group("step-collect") as g:
        g.text(336, 368, 278, spans=[("M  ", {"fill": INK, "weight": "bold"}), ("src/auth/login_service.py", {"fill": BODY})], size=17, font=FONT_MONO)
        g.text(336, 399, 278, spans=[("A  ", {"fill": COBALT, "weight": "bold"}), ("src/auth/email_login.py", {"fill": BODY})], size=17, font=FONT_MONO)
        g.text(336, 430, 278, spans=[("R  ", {"fill": SIGNAL_INK, "weight": "bold"}), ("legacy.js → archive", {"fill": BODY})], size=17, font=FONT_MONO)
        g.text(336, 467, 264, "READ-ONLY  /  NO WRITES", size=17, font=FONT_MONO, color=COBALT, letter_spacing=0.0)
        g.text(336, 502, 260, "只读 Git 命令取回每个改动文件；\n大文件、二进制与冲突先被识别。", size=19, font=FONT_BODY, color=BODY, leading=1.62)

    # Step 03 — one line of message, with code/spec typography.
    with s.group("step-compose") as g:
        g.rect(636, 366, 304, 62, fill=WHITE, stroke=LINE, stroke_width=1.1)
        g.rect(636, 366, 5, 62, fill=COBALT)
        g.text_box(
            (660, 366, 272, 62), spans=[
                ("feat(auth): ", {"font": FONT_MONO, "weight": "bold", "fill": COBALT}),
                ("增加邮箱登录", {"font": FONT_BODY, "weight": "bold", "fill": INK}),
            ],
            align="start", valign="middle", size=20,
        )
        g.text(636, 467, 304, "READ SPEC / WRITE MESSAGE", size=17, font=FONT_MONO, color=COBALT, letter_spacing=0.0)
        g.text(636, 502, 314, "读规范与示例，\n逐文件写 message 与理由；\n同构批量自动聚合。", size=19.5, font=FONT_BODY, color=BODY, leading=1.6)

    # Step 04 — two-key gate; no action is implied without both.
    with s.group("step-decide") as g:
        g.rect(980, 366, 22, 22, fill=VERMILION)
        g.text(985, 367, 15, "1", size=15, font=FONT_MONO, color=INK, weight="bold")
        g.text(1012, 364, 204, "审批语义", size=19, font=FONT_BODY, color=INK, weight="bold")
        g.rect(980, 402, 22, 22, fill=VERMILION)
        g.text(985, 403, 15, "2", size=15, font=FONT_MONO, color=INK, weight="bold")
        g.text(1012, 400, 204, "点名目标", size=19, font=FONT_BODY, color=INK, weight="bold")
        g.line(991, 434, 991, 452, stroke=SIGNAL_INK, stroke_width=2.2)
        g.polygon([(991, 462), (984, 450), (998, 450)], fill=SIGNAL_INK)
        g.text(980, 470, 236, "才进入：add + commit", size=17, font=FONT_BODY, color=SIGNAL_INK, weight="bold")
        g.text(980, 522, 236, "复制或微调。可选提交必须两把钥匙齐备；push 永远自己来。", size=18.5, font=FONT_BODY, color=BODY, leading=1.62)

    folio(s, 4)
    return s.save(svg_path("04_workflow.svg"))
