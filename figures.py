"""Drawing helpers for the written chapters. drawings/lNN.py uses them to write book/figures/*.svg.
Run after changing a drawing: python figures.py (all lectures) or python figures.py 2 (one lecture).
Each diagram is one or more 340-wide panels: side by side on a computer, stacked on a phone."""
import runpy, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "book/figures"
INK = {"teal": ("#24473f", "#3a9f86"), "copper": ("#4a3522", "#c98a52"), "blue": ("#22344d", "#5b8fd9"), "grey": ("#26282c", "#5a5d63")}


def box(x, y, w, h, text="", ink="grey", size=15):
    fill, line = INK[ink]
    label = f'<text class="name" x="{x + w / 2:g}" y="{y + h / 2 + size * .36:g}" text-anchor="middle" font-size="{size}">{text}</text>' if text != "" else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{min(6, h / 5):g}" fill="{fill}" stroke="{line}"/>{label}'


def say(x, y, text, name=False, anchor="start", size=15):
    return f'<text{" class=" + chr(34) + "name" + chr(34) if name else ""} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{size}">{text}</text>'


def wire(d, ink="#aaa69d"):
    return f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="2"/>'


def arrow(x, y, ink="#aaa69d"):                       # a downward arrow head whose tip is at x, y
    return f'<path d="M{x - 5} {y - 8}L{x} {y}L{x + 5} {y - 8}" fill="none" stroke="{ink}" stroke-width="2"/>'


def panel(alt, h, title, *parts):
    return f'<svg viewBox="0 0 340 {h}" role="img" aria-label="{alt}"><rect x="1" y="1" width="338" height="{h - 2}" rx="10" fill="none" stroke="#34373c"/>{say(16, 28, title, True)}{"".join(parts)}</svg>'


def save(name, *panels):
    (OUT / f"{name}.svg").write_text(f'<div class="pair">{"".join(panels)}</div>\n', encoding="utf-8", newline="\n")


if __name__ == "__main__":
    for f in [HERE / f"drawings/l{int(n):02d}.py" for n in sys.argv[1:]] or sorted((HERE / "drawings").glob("l[0-9][0-9].py")):
        runpy.run_path(str(f))
