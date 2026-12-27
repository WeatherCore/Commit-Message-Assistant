from deck_common import (
    BODY, COBALT, FONT_BODY, FONT_DISPLAY, FONT_MONO, INK, LINE, MUTED,
    PAPER, SIGNAL_INK, eyebrow, folio, new_slide, svg_path,
)


def build():
    s = new_slide(bg=PAPER)
    eyebrow(s, "05", "HARD BOUNDARIES")

    with s.group("boundary-heading") as g:
        g.text(62, 94, 680, "聪明之外，\n先把边界做硬。", size=54, font=FONT_DISPLAY, weight="bold", color=INK, leading=1.22)
        g.text(
            786, 114, 432,
            "采集器不只遍历 diff：\n它得知道什么时候停，\n什么时候别相信表面。",
            size=21, font=FONT_BODY, color=MUTED, leading=1.68,
        )

    # Hero constraint: 16 KB is the single-axis anchor for the page.
    with s.group("byte-cap") as g:
        g.text(64, 240, 480, "单文件体量硬上限", size=18.5, font=FONT_BODY, color=INK, weight="bold", letter_spacing=0.3)
        g.text(
            56, 262, 500,
            spans=[
                ("16", {"size": 194, "fill": COBALT}),
                (" KB", {"size": 66, "fill": INK}),
            ],
            font=FONT_MONO, weight="bold", leading=1.0,
        )
        g.text(66, 496, 480, "MAX_BODY_BYTES  =  16384", size=16.5, font=FONT_MONO, color=COBALT, weight="bold", letter_spacing=0.5)
        g.text(
            64, 528, 470,
            "行数截断之后，再加一道字节帽。\n单行压缩 JSON、minified JS，\n也撑不爆上下文。",
            size=21, font=FONT_BODY, color=BODY, leading=1.68,
        )

    rows = [
        ("01", "冲突，不听 diff 的转述。",
         "git ls-files --unmerged 权威枚举；\n冲突文件单列，不伪装成普通修改。"),
        ("02", "没 HEAD，也不丢 staged。",
         "全新仓库自动回退到 git diff --cached，\n还没第一次提交也能生成清单。"),
        ("03", "改名，只读变化的那一段。",
         "-M 同时传新旧路径，输出 rename from/to\n与改动行，不把整份文件重贴成新增。"),
    ]
    with s.group("edge-ledger") as g:
        for i, (num, title, detail) in enumerate(rows):
            top = 246 + i * 126
            g.line(660, top, 1216, top, stroke=LINE, stroke_width=1.1)
            g.text(660, top + 16, 44, num, size=15.5, font=FONT_MONO, color=COBALT, weight="bold")
            g.text(712, top + 11, 500, title, size=25, font=FONT_BODY, color=INK, weight="bold")
            g.text(712, top + 54, 500, detail, size=19.5, font=FONT_BODY, color=BODY, leading=1.63)

    folio(s, 7)
    return s.save(svg_path("07_boundaries.svg"))
