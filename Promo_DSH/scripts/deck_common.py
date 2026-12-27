from pathlib import Path
import sys

SKILL_DIR = Path(r"C:\Users\lenovo\.dsh\skills\PPT-master")
SCRIPTS_DIR = SKILL_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from svg_slide import Rect, Slide  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]

TOTAL = 13
REPO_URL = "https://github.com/WeatherCore/Commit-Message-Assistant"

# Palette — light, print-led, with semantic accents.
PAPER = "#F6F4ED"
WHITE = "#FFFFFF"
INK = "#141511"
BODY = "#2B2D28"
MUTED = "#565952"
LINE = "#D3D1C7"
MIST = "#E8ECF7"
COBALT = "#2846E8"
COBALT_DEEP = "#1B35B7"
VERMILION = "#F0522D"
SIGNAL_INK = "#A92F17"
ACID = "#DDEB5B"

# Windows-native cast only, so SVG preview and actual PowerPoint agree:
# Microsoft YaHei Bold for display, Microsoft YaHei for reading, Consolas for code.
FONT_DISPLAY = "Microsoft YaHei"
FONT_BODY = "Microsoft YaHei"
FONT_MONO = "Consolas"


def new_slide(role="content", bg=PAPER):
    return Slide(
        1280,
        720,
        lang="zh-CN",
        role=role,
        bg=bg,
        font=FONT_BODY,
        project_path=PROJECT,
    )


def eyebrow(s, index, label, color=INK, rule=LINE):
    with s.group("eyebrow", role="footer") as g:
        g.text(64, 43, 50, index, size=17, font=FONT_MONO, color=color, letter_spacing=1.3)
        g.line(108, 56, 142, 56, stroke=color, stroke_width=1.2)
        g.text(154, 43, 760, label, size=17, font=FONT_MONO, color=color, letter_spacing=1.0)


def folio(s, page, ink=INK, muted=MUTED, line=LINE):
    with s.group("folio", role="footer") as g:
        g.line(64, 676, 1216, 676, stroke=line, stroke_width=1)
        g.text(
            64,
            688,
            760,
            "COMMIT MESSAGE ASSISTANT  /  A READ-ONLY COMMIT RITUAL",
            size=15,
            font=FONT_MONO,
            color=muted,
            letter_spacing=0.7,
        )
        g.text(
            1216,
            688,
            100,
            f"{page:02d} / {TOTAL:02d}",
            size=15,
            font=FONT_MONO,
            color=ink,
            align="end",
            letter_spacing=0.6,
        )


def svg_path(name):
    return PROJECT / "svg_output" / name
