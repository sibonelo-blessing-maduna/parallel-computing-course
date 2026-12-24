"""Turns a textbook chapter (book/lNN-chNN.md) into HTML for the chapter page.

Markdown subset: ## headings (optionally "## Title {1:30}" to link the video), paragraphs, "- " and "1. " lists, | tables |,
``` code, $$ display maths $$. Inline: `code`, **bold**, *italic*, $maths$, [text](url).
Blocks:  :::note Title ... :::   :::exercise ... --- answer ... :::   :::figure file.svg | caption
         :::bars or :::lines followed by JSON and closed by ":::" (keys are documented on the functions below).
"""
import html, json, math, re, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
KATEX = HERE.parent / "kit/node_modules/katex"
INKS = {"copper": "#c98a52", "teal": "#3a9f86", "blue": "#5b8fd9"}   # validated together on the panel colour; always label directly
e = html.escape


class Chapter:
    def __init__(self, text, number):
        self.maths, self.figure, self.number, self.toc = [], 0, number, []
        self.html = self.blocks(text.replace("\r", ""))
        self.words = len(re.sub(r":::\w+|[{}\[\]\":,|]", " ", text).split())

    def tex(self, src, display):
        self.maths.append((src.strip(), display))
        return f"\x00{len(self.maths) - 1}\x00"

    def inline(self, s):
        keep = []
        def hold(x):
            keep.append(x)
            return f"\x01{len(keep) - 1}\x01"
        s = re.sub(r"`([^`]+)`", lambda m: hold(f"<code>{e(m[1])}</code>"), s)
        s = re.sub(r"(?<!\\)\$([^$]+)\$", lambda m: hold(self.tex(m[1], False)), s)
        s = e(s.replace("\\$", "$"), quote=False)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
        return re.sub("\x01(\\d+)\x01", lambda m: keep[int(m[1])], s)

    def caption(self, text):
        self.figure += 1
        return f"<figcaption><b>Figure {self.number}.{self.figure}.</b> {self.inline(text)}</figcaption>"

    def blocks(self, text):
        out, lines, i = [], text.split("\n"), 0
        def until(end):
            nonlocal i
            body = []
            while lines[i].strip() != end:
                body.append(lines[i]); i += 1
            i += 1
            return body
        while i < len(lines):
            line = lines[i].strip()
            if not line:
                i += 1
            elif line.startswith("```"):
                i += 1
                out.append(f"<pre><code>{code(chr(10).join(until('```')))}</code></pre>")
            elif line == "$$":
                i += 1
                out.append(f'<div class="formula">{self.tex(" ".join(until("$$")), True)}</div>')
            elif line.startswith(":::figure "):
                name, cap = (x.strip() for x in line[10:].split("|", 1))
                out.append(f'<figure><div class="wide">{(HERE / "book/figures" / name).read_text(encoding="utf-8")}</div>{self.caption(cap)}</figure>')
                i += 1
            elif line.startswith((":::bars", ":::lines")):
                i += 1
                spec = json.loads("\n".join(until(":::")))
                draw = bars if line == ":::bars" else plot
                out.append(f'<figure class="chart"><p class="title">{self.inline(spec["title"])}</p>{draw(spec)}{self.caption(spec["caption"])}{table(spec)}</figure>')
            elif line.startswith(":::"):
                kind, _, title = line[3:].partition(" ")
                i += 1
                body = "\n".join(until(":::"))
                if kind == "exercise":
                    ask, answer = body.split("\n---\n")
                    out.append(f'<div class="exercise">{self.blocks(ask)}<details><summary>Show the answer</summary><div>{self.blocks(answer)}</div></details></div>')
                else:
                    out.append(f'<aside class="note"><p class="title">{self.inline(title)}</p>{self.blocks(body)}</aside>')
            elif line.startswith("## "):
                m = re.match(r"## (.+?)(?: \{(\d+):(\d\d)\})?$", line)
                key = "read-" + re.sub(r"[^a-z0-9]+", "-", m[1].lower()).strip("-")
                self.toc.append((key, m[1]))
                watch = f'<button type="button" data-t="{int(m[2]) * 60 + int(m[3])}">Watch this part, {m[2]}:{m[3]}</button>' if m[2] else ""
                out.append(f'<h3 id="{key}">{self.number}.{len(self.toc)} {self.inline(m[1])}</h3>{watch}')
                i += 1
            elif line.startswith("|"):
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    rows.append([self.inline(c.strip()) for c in lines[i].strip().strip("|").split("|")]); i += 1
                head, body = rows[0], rows[2:]
                out.append('<div class="wide"><table><thead><tr>' + "".join(f"<th>{c}</th>" for c in head) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table></div>")
            elif re.match(r"(-|\d+\.) ", line):
                tag, items = ("ul" if line[0] == "-" else "ol"), []
                while i < len(lines) and re.match(r"(-|\d+\.) ", lines[i].strip()):
                    items.append(self.inline(re.sub(r"^(-|\d+\.) ", "", lines[i].strip()))); i += 1
                out.append(f"<{tag}>" + "".join(f"<li>{x}</li>" for x in items) + f"</{tag}>")
            else:
                para = []
                while i < len(lines) and lines[i].strip() and not re.match(r"(```|:::|## |\||\$\$$|- |\d+\. )", lines[i].strip()):
                    para.append(lines[i].strip()); i += 1
                out.append(f"<p>{self.inline(' '.join(para))}</p>")
        return "".join(out)


def code(src):
    rule = r"(?P<c>/\*.*?\*/|//[^\n]*)|(?P<p>#[^\n]*)|(?P<s>\"[^\"\n]*\")|(?P<k>\b(?:for|int|long|double|void|return|if|else|while|static|const|char)\b)"
    out, at = "", 0
    for m in re.finditer(rule, src, flags=re.S):
        out += e(src[at:m.start()], quote=False) + f'<i class="{m.lastgroup}">{e(m[0], quote=False)}</i>'
        at = m.end()
    return out + e(src[at:], quote=False)


def bars(d):
    """rows: [{label, parts: [[value, ink], ...], end}], names: {ink: meaning} (legend), max (optional)."""
    top = d.get("max") or max(sum(v for v, _ in r["parts"]) for r in d["rows"])
    key = "".join(f'<li><i style="background:{INKS[k]}"></i>{e(v)}</li>' for k, v in d.get("names", {}).items())
    rows = ""
    for r in d["rows"]:
        parts = "".join(f'<i style="width:{v / top * 100:.2f}%;background:{INKS[k]}" title="{e(d.get("names", {}).get(k, r["label"]))}: {v:g}"></i>' for v, k in r["parts"])
        rows += f'<div><span>{e(r["label"])}</span><div>{parts}<b>{e(r["end"])}</b></div></div>'
    return (f'<ul class="key">{key}</ul>' if key else "") + f'<div class="bars">{rows}</div>'


def plot(d):
    """x: [...] (drawn on a log2 axis, or evenly with "axis": "linear"), series: [{name, ink, y: [...]}], ymax, yticks, xlabel, ylabel.
    "yscale": "log" with "ymin" gives a logarithmic y axis."""
    return f'<div class="large">{draw_plot(d, 720, 400, 2)}</div><div class="small">{draw_plot(d, 370, 340, 4)}</div>'


def draw_plot(d, W, H, every):
    L, R, T, B = (52, 118, 26, 52) if W > 500 else (34, 88, 26, 52)
    scale = float if d.get("axis") == "linear" else math.log2
    x0, x1 = scale(d["x"][0]), scale(d["x"][-1])
    X = lambda v: L + (scale(v) - x0) / (x1 - x0) * (W - L - R)
    y0, y1 = (math.log10(d["ymin"]), math.log10(d["ymax"])) if d.get("yscale") == "log" else (0, d["ymax"])
    Y = lambda v: H - B - ((math.log10(v) if d.get("yscale") == "log" else v) - y0) / (y1 - y0) * (H - T - B)
    s = "".join(f'<path class="grid" d="M{L} {Y(t):.1f}H{W - R}"/><text x="{L - 10}" y="{Y(t) + 5:.1f}" text-anchor="end">{t:,}</text>' for t in d["yticks"])
    s += "".join(f'<text x="{X(v):.1f}" y="{H - B + 22}" text-anchor="middle">{v:,}</text>' for k, v in enumerate(d["x"]) if k % every == 0)
    s += f'<text x="{(L + W - R) / 2}" y="{H - 8}" text-anchor="middle">{e(d["xlabel"])}</text><text x="{max(0, L - 40)}" y="14">{e(d["ylabel"])}</text>'
    for q in d["series"]:
        pts = " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in zip(d["x"], q["y"]))
        s += f'<polyline points="{pts}" stroke="{INKS[q["ink"]]}"/><text class="name" x="{W - R + 10}" y="{Y(q["y"][-1]) + 5:.1f}">{e(q["name"])}</text>'
    step = (W - L - R) / (len(d["x"]) - 1)
    for k, v in enumerate(d["x"]):              # hover or tap a column to read its values; no script needed
        side = X(v) < W / 2
        tip = "".join(f'<tspan x="{X(v) + (12 if side else -12):.1f}" dy="{0 if j == 0 else 20}">{e(t)}</tspan>' for j, t in enumerate([f"{v:,} {d['unit']}"] + [f"{q['name']}: {q['y'][k]:g}" for q in d["series"]]))
        dots = "".join(f'<circle cx="{X(v):.1f}" cy="{Y(q["y"][k]):.1f}" r="5" fill="{INKS[q["ink"]]}"/>' for q in d["series"])
        bx = X(v) + (4 if side else -146)
        s += f'<g class="hit" tabindex="-1"><rect x="{X(v) - step / 2:.1f}" y="{T}" width="{step:.1f}" height="{H - T - B}" fill="transparent"/><g><path class="cross" d="M{X(v):.1f} {T}V{H - B}"/>{dots}<rect class="tip" x="{bx:.1f}" y="{T}" width="142" height="{30 + 20 * len(d["series"])}" rx="6"/><text class="name" y="{T + 21}" text-anchor="{"start" if side else "end"}">{tip}</text></g></g>'
    return f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{e(re.sub(r"[$*`]", "", d["title"]))}">{s}</svg>'


def table(d):
    if "x" in d:
        head, rows = [d["xlabel"]] + [q["name"] for q in d["series"]], [[f"{v:,}"] + [f"{q['y'][k]:g}" for q in d["series"]] for k, v in enumerate(d["x"])]
    else:
        inks = list(d.get("names", {})) or [None]
        head = [""] + ([d["names"][k] for k in inks] if inks[0] else []) + [d.get("endname", "Value")]
        rows = [[r["label"]] + ([f"{dict((b, a) for a, b in r['parts']).get(k, 0):g}" for k in inks] if len(inks) > 1 else []) + [r["end"]] for r in d["rows"]]
        if len(inks) == 1 or not inks[0]:
            head = ["", d.get("endname", "Value")]
    cells = lambda t, r: "".join(f"<{t}>{e(c)}</{t}>" for c in r)
    return f'<details class="data"><summary>Show the numbers</summary><div class="wide"><table><thead><tr>{cells("th", head)}</tr></thead><tbody>{"".join("<tr>" + cells("td", r) + "</tr>" for r in rows)}</tbody></table></div></details>'


def load(ids, lecture=None, up_to=99):
    """All written chapters as {(lecture, chapter): Chapter}. Every formula is rendered in one KaTeX run; bad maths stops the build."""
    out = {}
    for f in sorted((HERE / "book").glob("l[0-9][0-9]-ch[0-9][0-9].md")):
        at = int(f.stem[1:3]), int(f.stem[6:8])
        if (lecture and at[0] != lecture) or at[0] > up_to:
            continue
        if at not in ids:
            raise SystemExit(f"{f.name}: no such chapter")
        out[at] = Chapter(f.read_text(encoding="utf-8"), f"{at[0]}.{at[1]}")
    jobs = [m for c in out.values() for m in c.maths]
    if jobs:
        js = "const k=require(process.argv[1]);let s='';process.stdin.on('data',d=>s+=d).on('end',()=>console.log(JSON.stringify(JSON.parse(s).map(([t,d])=>k.renderToString(t,{displayMode:d,throwOnError:true})))))"
        run = subprocess.run(["node", "-e", js, str(KATEX / "dist/katex.js")], input=json.dumps(jobs), capture_output=True, text=True, encoding="utf-8")
        if run.returncode:
            raise SystemExit("KaTeX: " + run.stderr[-600:])
        done = iter(json.loads(run.stdout))
        for c in out.values():
            mine = [next(done) for _ in c.maths]
            c.html = re.sub("\x00(\\d+)\x00", lambda m: mine[int(m[1])], c.html)
    return out
