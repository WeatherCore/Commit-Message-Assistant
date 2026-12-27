from pathlib import Path
import importlib
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

PAGES = [
    ("01_cover.svg", "slide_01"),
    ("02_hook.svg", "slide_02"),
    ("03_promise.svg", "slide_03"),
    ("04_workflow.svg", "slide_04"),
    ("05_similar_group.svg", "slide_05"),
    ("06_commit_groups.svg", "slide_06"),
    ("07_boundaries.svg", "slide_07"),
    ("08_safety.svg", "slide_08"),
    ("09_interlude.svg", "slide_09"),
    ("10_conventions.svg", "slide_10"),
    ("11_start.svg", "slide_11"),
    ("12_selftest.svg", "slide_12"),
    ("13_closing.svg", "slide_13"),
]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    selected = {int(a) for a in argv} if argv else set(range(1, len(PAGES) + 1))
    for i, (_, module_name) in enumerate(PAGES, 1):
        if i not in selected:
            continue
        module = importlib.import_module(module_name)
        out = module.build()
        print(f"P{i:02d} -> {out}")


if __name__ == "__main__":
    main()
