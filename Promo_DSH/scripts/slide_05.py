from deck_common import (
    ACID, BODY, COBALT, FONT_BODY, FONT_DISPLAY, FONT_MONO, INK, LINE, MIST,
    MUTED, PAPER, SIGNAL_INK, VERMILION, WHITE, eyebrow, folio, new_slide, svg_path,
)


def build():
    s = new_slide(bg=PAPER)
    eyebrow(s, "03", "READ THE BATCH")

    with s.group("batch-heading") as g:
        g.text(
            62, 96, 720, "不是一条一条写。\n是先看懂这一批。",
            size=54, font=FONT_DISPLAY, weight="bold", color=INK, leading=1.23,
        )
        g.text(
            792, 116, 424,
            "路径里的数字先归一化。\n同模式、达到 3 个，自动标为相似组。",
            size=21, font=FONT_BODY, color=MUTED, leading=1.68,
        )

    # Left: ten same-shape files fanned like examination slips.
    with s.group("batch-file-fan") as g:
        g.text(64, 248, 380, "A  /  10 FILES, ONE SHAPE", size=17, font=FONT_MONO, color=COBALT, letter_spacing=0.7, weight="bold")
        for i, year in enumerate(range(2015, 2025)):
            x = 64 + i * 4
            y = 286 + i * 29
            if i == 0:
                g.rect(x, y, 332, 28, fill=COBALT)
                g.text(
                    x + 14, y + 5, 306,
                    "data/2015.json  ·  代表详列",
                    size=18, font=FONT_BODY, color=WHITE, weight="bold",
                )
            else:
                g.rect(x, y, 332, 28, fill=WHITE if i % 2 == 0 else MIST, stroke=LINE, stroke_width=0.9)
                g.text(
                    x + 14, y + 5, 300,
                    f"+  data/{year}.json",
                    size=18, font=FONT_MONO, color=BODY,
                )

    with s.group("batch-arrow") as g:
        g.text(518, 362, 100, "聚合", size=22, font=FONT_BODY, color=COBALT, weight="bold", align="center")
        g.line(464, 425, 570, 425, stroke=COBALT, stroke_width=4, marker_end="arrow")
        g.text(522, 443, 116, "10 → 1", size=25, font=FONT_MONO, color=INK, align="center", weight="bold")

    # Right: one message plane, with range and count kept intact.
    with s.group("batch-result") as g:
        g.text(592, 248, 500, "B  /  ONE COMMIT MESSAGE", size=17, font=FONT_MONO, color=COBALT, letter_spacing=0.7, weight="bold")
        g.text(592, 271, 560, "只写一条：主题带上范围与数量。", size=19, font=FONT_BODY, color=MUTED)

        g.rect(592, 306, 624, 128, fill=COBALT)
        g.text(620, 321, 550, "SIMILAR_GROUP  →  1 MESSAGE", size=17, font=FONT_MONO, color=WHITE, letter_spacing=0.6, opacity=0.8)
        g.text(620, 344, 420, "feat(data):", size=24, font=FONT_MONO, color=ACID, weight="bold")
        g.text(
            620, 380, 568,
            "按年份切分数据为 2015–2024 共 10 份 JSON",
            size=24, font=FONT_BODY, color=WHITE, weight="bold",
        )

        # Legend: shape + text, never color alone.
        g.rect(592, 478, 15, 15, fill=COBALT)
        g.text(616, 472, 170, "代表文件详列", size=18, font=FONT_BODY, color=INK, weight="bold")
        g.rect(783, 478, 15, 15, fill=WHITE, stroke=INK, stroke_width=1.2)
        g.text(807, 472, 170, "其余只留路径", size=18, font=FONT_BODY, color=INK)
        g.polygon([(985, 478), (993, 486), (985, 494), (977, 486)], fill=VERMILION)
        g.text(1003, 472, 214, "离群成员转详列", size=18, font=FONT_BODY, color=INK)

        g.text(
            592, 526, 624,
            "离群判据在新增 / 修改 / 改名三组保持一致：\n与代表体量相差 >2× 或 <½，就转详列，不把异常批量折叠。",
            size=20.5, font=FONT_BODY, color=BODY, leading=1.64,
        )

    with s.group("batch-source") as g:
        g.text(
            64, 626, 1152,
            "示例：data/2015.json … data/2024.json 同构批量文件（见 references/message-style-guide.md）。",
            size=17, font=FONT_BODY, color=MUTED,
        )

    folio(s, 5)
    return s.save(svg_path("05_similar_group.svg"))
