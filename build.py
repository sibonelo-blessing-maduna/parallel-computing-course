"""Build the course website: python website/build.py [--url https://example.netlify.app] [--no-images]

Reads the lecture folders (never writes to them) and writes website/dist/, a static site ready for Netlify.
Titles, links, timestamps and questions come from youtube_meta.json + upload_rows.json (Lecture 1: UPLOAD_SHEET.md).
"""
import argparse, html, json, re, shutil, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
import book

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC, DIST = HERE / "src", HERE / "dist"
COURSE = json.loads((ROOT / "course.json").read_text(encoding="utf-8"))
CHANNEL = COURSE["channel"]
PARTS = [
    ("foundations", "Foundations", "Why machines went parallel, how they are wired together, and how to design a program for them.", range(1, 4)),
    ("openmp", "OpenMP", "Threads that share memory: parallel regions, worksharing loops, reductions and tasks.", range(4, 7)),
    ("mpi", "MPI", "Processes that send messages: point-to-point, collectives, datatypes and communicators.", range(7, 11)),
]
# Google Analytics 4 Measurement ID ("G-..."). Empty means no analytics code runs and no notice is shown.
ANALYTICS_ID = ""
# The 3D models on the home page (src/scene.js) and the chapter each one opens: (lecture, chapter).
MODELS = [("chip", "Processing elements", (1, 1)), ("torus", "Torus", (2, 7)), ("hypercube", "Hypercube", (2, 8)),
          ("node", "Compute node", (1, 4)), ("fork", "Fork and join", (4, 2))]
# Known mistakes in published videos, shown on the chapter page.
CORRECTIONS = {(7, 8): "Two headings in this video read “MS per operation”. The unit is µs (microseconds), not milliseconds."}
e = html.escape


def secs(t):
    out = 0
    for p in t.split(":"):
        out = out * 60 + int(p)
    return out


def clock(s):
    s = int(round(s))
    return f"{s//3600}:{s%3600//60:02d}:{s%60:02d}" if s >= 3600 else f"{s//60}:{s%60:02d}"


def spoken(s):
    m = round(s / 60)
    h, m = divmod(m, 60)
    return " ".join(x for x in (f"{h} hour{'s' * (h > 1)}" if h else "", f"{m} min" if m else "") if x)


def lecture1_rows(folder):
    """Lecture 1 has no upload_rows.json; its upload sheet holds the same fields."""
    text = (folder / "UPLOAD_SHEET.md").read_text(encoding="utf-8")
    rows = []
    for block in re.split(r"^## (?=ch\d\d-)", text, flags=re.M)[1:]:
        f = {k: v.strip() for k, v in re.findall(r"\*\*(?:Education → )?(Title|Description|Problems)\*\*[^\n]*\n+```\n(.*?)\n```", block, flags=re.S)}
        rows.append({"name": block.split()[0], "title": f["Title"], "desc": f["Description"], "problems": f.get("Problems", "")})
    return rows


def timed(text):
    return [{"t": secs(a), "text": b} for a, b in re.findall(r"^((?:\d+:)?\d+:\d\d) (.+)$", text or "", flags=re.M)]


def short_title(t):
    t = re.sub(r"\s*·\s*Parallel Computing L\d+ Ch\d+$", "", t)
    return re.sub(r",?\s+step by step$", "", t, flags=re.I)


def transcript(vtt, sections):
    """Group caption cues under the section they are spoken in."""
    out = [[] for _ in sections]
    for block in re.split(r"\n\s*\n", vtt.read_text(encoding="utf-8").replace("\r", "")):
        m = re.search(r"((?:\d+:)?\d\d:\d\d)\.\d+ --> .*\n(.+)", block, flags=re.S)
        if m:
            t = secs(m[1])
            i = max([k for k, s in enumerate(sections) if s["t"] <= t + 1] or [0])
            out[i].append(re.sub(r"<[^>]+>", "", " ".join(m[2].split("\n"))).strip())
    return [html.unescape(" ".join(x)) for x in out]


def load():
    lectures = []
    for n in range(1, len(COURSE["lecture_titles"]) + 1):
        folder = ROOT / f"Lecture {n:02d}"
        meta = json.loads((folder / "youtube_meta.json").read_text(encoding="utf-8"))
        urls = {k[:4]: v["url"] for k, v in meta.items() if k.startswith("ch")}
        rows = json.loads((folder / "upload_rows.json").read_text(encoding="utf-8"))["rows"] if n > 1 else lecture1_rows(folder)
        art, chapters = folder / "Mindmap+Photographics", []
        for row in sorted(rows, key=lambda r: r["name"]):
            c = int(row["name"][2:4])
            d = folder / "Video Lecture" / row["name"]
            head, _, marks = row["desc"].partition("\nChapters\n")
            lines = [l.strip() for l in head.split("\n") if l.strip()]
            lines = [l for l in lines if not re.match(r"(Playlist|Prerequisite|Next|Previous):|Based on COMS|Drop your questions", l)]
            summary = re.sub(r"^In this chapter:\s*", "", lines[0])
            sections = timed(marks)
            chapters.append({
                "n": c, "title": short_title(row["title"]), "id": urls[row["name"][:4]].rsplit("/", 1)[-1],
                "path": f"/lecture-{n}/{c}-{row['name'][5:]}/", "summary": summary[0].upper() + summary[1:], "notes": lines[1:],
                "sections": sections, "questions": timed(row["problems"]),
                "secs": json.loads((d / "build/timeline.json").read_text(encoding="utf-8"))["total"],
                "words": transcript(d / "out" / f"{row['name']}.vtt", sections),
                "thumb": d / "out/thumbnail.png", "card": next(art.glob(f"L{n:02d}_Ch{c:02d}_*.png")),
            })
        lectures.append({"n": n, "title": COURSE["lecture_titles"][str(n)], "playlist": meta["playlist_url"], "chapters": chapters,
                         "secs": sum(c["secs"] for c in chapters), "path": f"/lecture-{n}/",
                         "part": next(p[0] for p in PARTS if n in p[3]),
                         "map": art / f"L{n:02d}_mindmap.png", "sheet": art / f"L{n:02d}_cheatsheet.pdf"})
    return lectures


def check(lectures):
    """Stop the build if the data would give a broken page."""
    bad, ids = [], []
    for l in lectures:
        if [c["n"] for c in l["chapters"]] != list(range(1, len(l["chapters"]) + 1)):
            bad.append(f"L{l['n']}: chapters are not 1..n")
        for c in l["chapters"]:
            w = f"L{l['n']} Ch{c['n']}"
            ids.append(c["id"])
            if not re.fullmatch(r"[\w-]{11}", c["id"]): bad.append(f"{w}: bad video id {c['id']!r}")
            if not c["sections"] or c["sections"][0]["t"] != 0: bad.append(f"{w}: sections missing or not from 0:00")
            if [s["t"] for s in c["sections"]] != sorted(s["t"] for s in c["sections"]): bad.append(f"{w}: sections out of order")
            if c["sections"] and c["sections"][-1]["t"] >= c["secs"]: bad.append(f"{w}: section after the end")
            if not all(c["words"]): bad.append(f"{w}: a section has no transcript")
    if len(set(ids)) != len(ids): bad.append("duplicate video ids")
    if bad: sys.exit("Build stopped:\n  " + "\n  ".join(bad))


ANALYTICS_NOTE = ' With your permission, Google Analytics counts visits. <button type="button" id="choices">Change your choice</button>'


def back(parent):
    """Goes to the page the visitor came from; without history or JavaScript it opens the parent page."""
    return f'<a class="back" href="{parent}"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M12 4l-6 6 6 6"/></svg>Back</a>'


def reading(b):
    """The written chapter, laid out like a textbook page."""
    toc = "".join(f'<li><a href="#{k}">{e(t)}</a></li>' for k, t in b.toc)
    return (f'<section class="book" id="read" aria-label="Read the chapter"><nav aria-label="In this chapter"><h2>Read the chapter</h2>'
            f'<p>About {max(1, round(b.words / 200))} minutes</p><ol>{toc}</ol></nav><div class="text">{b.html}</div></section>')


def page(title, desc, body, url, base, image=None, cls=""):
    og = f'<link rel="canonical" href="{base}{url}"><meta property="og:url" content="{base}{url}">' if base else ""
    og += f'<meta property="og:image" content="{base}{image}"><meta name="twitter:card" content="summary_large_image">' if base and image else ""
    links = "".join(f'<a href="/#{p[0]}">{p[1]}</a>' for p in PARTS)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc[:300])}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc[:300])}">{og}
{f'<meta name="analytics" content="{e(ANALYTICS_ID)}">' if ANALYTICS_ID else ""}<meta name="theme-color" content="#0c0d0f"><link rel="icon" href="/img/icon.png">
<link rel="preload" href="/fonts/montserrat-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
{'<link rel="stylesheet" href="/vendor/katex/katex.min.css"><link rel="stylesheet" href="/book.css">' if cls == "reads" else ""}<link rel="stylesheet" href="/site.css"><script src="/site.js" defer></script>{'<script type="module" src="/scene.js"></script>' if cls == "home" else ""}</head>
<body class="{cls}"><a class="skip" href="#main">Skip to content</a>
<header class="top"><a class="brand" href="/"><img src="/img/monogram.webp" alt="" width="44" height="26"><span>Parallel Computing</span></a>
<nav aria-label="Course parts">{links}</nav></header>
<main id="main">{body}</main>
<footer><p>{e(COURSE['credit'])} Narration and animation: {e(CHANNEL)}.</p>
<p>Videos play from YouTube, which loads only when you press play. Your progress is kept in this browser.{ANALYTICS_NOTE if ANALYTICS_ID else ""}</p></footer></body></html>"""


def chapter_link(c, here=False):
    cur = ' aria-current="page"' if here else ""
    return (f'<li data-id="{c["id"]}"><a href="{c["path"]}"{cur}><span class="num">{c["n"]}</span>'
            f'<span class="name">{e(c["title"])}</span><span class="time">{clock(c["secs"])}</span></a></li>')


def home(lectures, base):
    chapters = [c for l in lectures for c in l["chapters"]]
    total = sum(l["secs"] for l in lectures)
    find = {(l["n"], c["n"]): c for l in lectures for c in l["chapters"]}
    models = "".join(f'<a href="{find[at]["path"]}" data-model="{key}"><span>{name}</span></a>' for key, name, at in MODELS)
    parts = ""
    for key, name, about, span in PARTS:
        items = ""
        for l in (x for x in lectures if x["n"] in span):
            rows = "".join(chapter_link(c).replace("<li ", '<li data-find="' + e(" ".join([c["title"], *(s["text"] for s in c["sections"])]).lower()) + '" ', 1) for c in l["chapters"])
            items += (f'<article class="lecture"><header><p>Lecture {l["n"]}</p><h3><a href="{l["path"]}">{e(l["title"])}</a></h3>'
                      f'<p class="meta">{len(l["chapters"])} chapters, {spoken(l["secs"])}<span class="done" data-ids="{" ".join(c["id"] for c in l["chapters"])}"></span></p></header>'
                      f'<ol class="chapters">{rows}</ol></article>')
        parts += f'<section class="part {key}" id="{key}"><header><h2>{name}</h2><p>{about}</p></header>{items}</section>'
    body = f"""<section class="hero"><div class="lead"><h1>Parallel Computing, step by step</h1>
<div><p>{len(chapters)} short videos in {len(lectures)} lectures, {spoken(total)} in all. Start with what a parallel computer is and finish by building your own MPI communicators.</p>
<p class="actions"><a class="button" id="start" href="{chapters[0]['path']}">Start with Lecture 1</a></p></div></div>
</section>
<section class="scene" aria-label="Models from the videos"><canvas aria-hidden="true"></canvas>{models}</section>
<div class="find"><label for="q">Find a topic</label><input id="q" type="search" placeholder="false sharing, MPI_Reduce, hypercube" autocomplete="off"><p id="found" role="status"></p></div>
{parts}"""
    return page(f"Parallel Computing, step by step | {CHANNEL}", f"{len(chapters)} short video lessons on parallel computing, OpenMP and MPI, chapter by chapter.", body, "/", base, f"/img/thumb/{chapters[0]['id']}.webp", "home")


def lecture_page(l, lectures, base):
    cards = "".join(f'<li data-id="{c["id"]}"><a href="{c["path"]}"><span class="pic"><img loading="lazy" src="/img/small/{c["id"]}.webp" alt="" width="640" height="360"><span class="time">{clock(c["secs"])}</span></span>'
                    f'<span class="name">{c["n"]}. {e(c["title"])}</span></a></li>' for c in l["chapters"])
    i = lectures.index(l)
    body = f"""<div class="{l['part']}"><section class="intro"><div class="crumb">{back("/")}<p><a href="/">All lectures</a></p></div><h1>Lecture {l['n']}: {e(l['title'])}</h1>
<p>{len(l['chapters'])} chapters, {spoken(l['secs'])}<span class="done" data-ids="{' '.join(c['id'] for c in l['chapters'])}"></span></p>
<p class="actions"><a class="button" href="{l['chapters'][0]['path']}">Start chapter 1</a><a class="quiet" href="/files/lecture-{l['n']}-cheatsheet.pdf">Cheat sheet (PDF)</a><a class="quiet" href="{e(l['playlist'])}">YouTube playlist</a></p></section>
<ol class="cards">{cards}</ol>
<section class="map"><h2>The lecture on one page</h2><a href="/img/map/{l['n']}.webp"><img loading="lazy" src="/img/map/{l['n']}.webp" width="2400" height="1350" alt="Mind map of Lecture {l['n']}, {e(l['title'])}, covering its chapters"></a></section>
{pager(lectures[i-1] if i else None, lectures[i+1] if i+1 < len(lectures) else None, "lecture", lambda x: f"Lecture {x['n']}: {x['title']}")}</div>"""
    return page(f"Lecture {l['n']}: {l['title']} | Parallel Computing", f"Lecture {l['n']}, {l['title']}: " + ", ".join(c["title"] for c in l["chapters"]), body, l["path"], base, f"/img/thumb/{l['chapters'][0]['id']}.webp")


def pager(prev, nxt, word, name):
    a = f'<a class="prev" href="{prev["path"]}"><span>Previous {word}</span>{e(name(prev))}</a>' if prev else "<span></span>"
    b = f'<a class="next" href="{nxt["path"]}"><span>Next {word}</span>{e(name(nxt))}</a>' if nxt else "<span></span>"
    return f'<nav class="pager" aria-label="Previous and next {word}">{a}{b}</nav>'


def chapter_page(l, c, prev, nxt, base, text=None):
    ends = [s["t"] for s in c["sections"][1:]] + [c["secs"]]
    sections = "".join(f'<li><button type="button" data-t="{s["t"]}" data-end="{end:.0f}"><span class="time">{clock(s["t"])}</span><span>{e(s["text"])}</span></button></li>' for s, end in zip(c["sections"], ends))
    asks = "".join(f'<li><p>{e(q["text"])}</p><button type="button" data-t="{q["t"]}">Watch the answer at {clock(q["t"])}</button></li>' for q in c["questions"])
    link = lambda t: re.sub(r"https?://[^\s,)]+", lambda m: f'<a href="{m[0]}">{m[0]}</a>', e(t))
    notes = "".join(f"<p>{link(x)}</p>" for x in c["notes"])
    words = "".join(f'<h3>{e(s["text"])}</h3><p>{e(w)}</p>' for s, w in zip(c["sections"], c["words"]))
    fix = CORRECTIONS.get((l["n"], c["n"]))
    body = f"""<div class="watch {l['part']}" data-video="{c['id']}" data-title="{e(c['title'])}" data-chapter="L{l['n']} Ch{c['n']}">
<div class="crumb">{back(l['path'])}<p><a href="/">All lectures</a> / <a href="{l['path']}">Lecture {l['n']}: {e(l['title'])}</a></p></div>
<div class="stage"><div class="screen" id="screen"><a id="play" href="https://www.youtube.com/watch?v={c['id']}" aria-label="Play {e(c['title'])}"><img src="/img/thumb/{c['id']}.webp" alt="" width="1280" height="720" fetchpriority="high"><svg viewBox="0 0 80 80" aria-hidden="true"><circle cx="40" cy="40" r="39"/><path d="M32 24l26 16-26 16z"/></svg></a></div>
<nav class="sections" aria-label="Sections of this video"><h2>In this video</h2><ol>{sections}</ol></nav></div>
<div class="about"><div><h1>{e(c['title'])}</h1><p class="meta">Chapter {c['n']} of {len(l['chapters'])}, {clock(c['secs'])}</p><p class="summary">{e(c['summary'])}</p>
{f'<p class="fix"><b>Correction.</b> {e(fix)}</p>' if fix else ''}<p class="actions">{'<a class="button" href="#read">Read the chapter</a>' if text else ""}<button type="button" class="quiet" id="mark" aria-pressed="false">Mark as watched</button><a class="quiet" href="https://www.youtube.com/watch?v={c['id']}">Open on YouTube</a></p></div>
{f'<section class="asks"><h2>Check yourself</h2><ol>{asks}</ol></section>' if asks else ''}</div>
{pager(prev, nxt, "chapter", lambda x: x["title"])}
{reading(text) if text else ""}
<section class="card"><h2>Revision card</h2><a href="/img/card/{c['id']}.webp"><img loading="lazy" src="/img/card/{c['id']}.webp" width="1920" height="1080" alt="Revision card with the main takeaways of {e(c['title'])}"></a></section>
{f'<details><summary>Machine, measurements and slide notes</summary><div>{notes}</div></details>' if notes else ''}
<details><summary>Transcript</summary><div>{words}</div></details>
<section class="rest"><h2>All of Lecture {l['n']}</h2><ol class="chapters">{''.join(chapter_link(x, x is c) for x in l['chapters'])}</ol></section></div>"""
    return page(f"{c['title']} | Parallel Computing L{l['n']} Ch{c['n']}", c["summary"], body, c["path"], base, f"/img/thumb/{c['id']}.webp", "reads" if text else "")


def image(job):
    src, dst, width = job
    if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
        return 0
    dst.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        im = im.convert("RGB")
        im.resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(dst, "WEBP", quality=82, method=4)
    return 1


def brand():
    """Light silver monogram for the dark header, and a square icon."""
    out = DIST / "img"
    out.mkdir(parents=True, exist_ok=True)
    alpha = Image.open(ROOT / "_Video Production/youtube-channel/brand/monogram-silver.png").convert("RGBA").getchannel("A")
    mark = Image.new("RGBA", alpha.size, "#edeae3")
    mark.putalpha(alpha)
    mark.thumbnail((176, 176), Image.LANCZOS)
    mark.save(out / "monogram.webp", quality=90)
    icon = Image.new("RGBA", (192, 192), "#0c0d0f")
    icon.alpha_composite(mark, ((192 - mark.width) // 2, (192 - mark.height) // 2))
    icon.save(out / "icon.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="", help="public address, for canonical and share-preview tags")
    ap.add_argument("--no-images", action="store_true", help="skip image conversion")
    ap.add_argument("--book-to", type=int, default=99, help="leave out written chapters after this lecture (while they are being written)")
    a = ap.parse_args()
    if ANALYTICS_ID and not re.fullmatch(r"G-[A-Z0-9]{6,12}", ANALYTICS_ID):
        sys.exit(f"ANALYTICS_ID {ANALYTICS_ID!r} is not a Measurement ID (G-...)")
    base = a.url.rstrip("/")
    lectures = load()
    check(lectures)
    texts = book.load({(l["n"], c["n"]) for l in lectures for c in l["chapters"]}, up_to=a.book_to)
    for old in DIST.glob("**/*.html"):
        old.unlink()

    def write(url, text):
        f = DIST / url.strip("/") / "index.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")

    flat = [(l, c) for l in lectures for c in l["chapters"]]
    write("/", home(lectures, base))
    for l in lectures:
        write(l["path"], lecture_page(l, lectures, base))
    for i, (l, c) in enumerate(flat):
        write(c["path"], chapter_page(l, c, flat[i-1][1] if i else None, flat[i+1][1] if i + 1 < len(flat) else None, base, texts.get((l["n"], c["n"]))))
    (DIST / "404.html").write_text(page("Page not found | Parallel Computing", "Page not found", f'<section class="intro"><div class="crumb">{back("/")}</div><h1>That page isn’t here</h1><p class="actions"><a class="button" href="/">See all lectures</a></p></section>', "/404.html", ""), encoding="utf-8")
    for f in ("site.css", "site.js", "scene.js", "book.css"):
        shutil.copy2(SRC / f, DIST / f)
    shutil.copytree(ROOT / "lecture-factory/engine/fonts", DIST / "fonts", dirs_exist_ok=True)
    bold = "source-serif-4-latin-600-normal.woff2"
    shutil.copy2(ROOT / "kit/node_modules/@fontsource/source-serif-4/files" / bold, DIST / "fonts" / bold)
    (DIST / "files").mkdir(exist_ok=True)
    (DIST / "vendor").mkdir(exist_ok=True)
    three = ROOT / "kit/node_modules/three"
    shutil.copy2(three / "build/three.module.min.js", DIST / "vendor/three.module.min.js")
    shutil.copy2(three / "LICENSE", DIST / "vendor/LICENSE-three.txt")
    for l in lectures:
        shutil.copy2(l["sheet"], DIST / f"files/lecture-{l['n']}-cheatsheet.pdf")
    kat = DIST / "vendor/katex"
    (kat / "fonts").mkdir(parents=True, exist_ok=True)
    shutil.copy2(book.KATEX / "LICENSE", kat / "LICENSE.txt")
    sheet = (book.KATEX / "dist/katex.min.css").read_text(encoding="utf-8")      # woff2 only; every current browser reads it
    (kat / "katex.min.css").write_text(re.sub(r",url\([^)]+\.(?:woff|ttf)\) format\([^)]+\)", "", sheet), encoding="utf-8")
    for f in (book.KATEX / "dist/fonts").glob("*.woff2"):
        shutil.copy2(f, kat / "fonts" / f.name)
    if base:
        locs = ["/"] + [l["path"] for l in lectures] + [c["path"] for _, c in flat]
        (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{base}{x}</loc></url>" for x in locs) + "</urlset>", encoding="utf-8")
    made = 0
    if not a.no_images:
        brand()
        jobs = [(l["map"], DIST / f"img/map/{l['n']}.webp", 2400) for l in lectures]
        for _, c in flat:
            jobs += [(c["thumb"], DIST / f"img/thumb/{c['id']}.webp", 1280), (c["thumb"], DIST / f"img/small/{c['id']}.webp", 640), (c["card"], DIST / f"img/card/{c['id']}.webp", 1920)]
        with ThreadPoolExecutor(3) as pool:
            made = sum(pool.map(image, jobs))
    print(f"{len(lectures)} lectures, {len(flat)} chapters, {spoken(sum(l['secs'] for l in lectures))}; {made} images converted, {len(texts)} written chapters -> {DIST}")


if __name__ == "__main__":
    main()
