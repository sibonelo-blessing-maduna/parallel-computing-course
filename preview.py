"""Checks the written chapters of one lecture and photographs them: python preview.py 2 [chapter ...] --out <folder>
Reports mistakes in the text, then saves two contact sheets of every figure (computer and phone width) and one picture per chapter."""
import argparse, re, subprocess, threading, urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import book
from sources import chapters

HERE = Path(__file__).resolve().parent
a = argparse.ArgumentParser()
a.add_argument("lecture", type=int); a.add_argument("only", type=int, nargs="*"); a.add_argument("--out", required=True)
a = a.parse_args()
info = {n: (url, t["total"], {int(s["start"]) for s in t["scenes"]}) for n, d, url, t in chapters(a.lecture)}
texts = {k[1]: v for k, v in book.load({(a.lecture, n) for n in info}, a.lecture).items() if not a.only or k[1] in a.only}
links = {p.parent.relative_to(HERE / "dist").as_posix() for p in (HERE / "dist").rglob("index.html")}
bad = 0
for n, c in sorted(texts.items()):
    src = (HERE / f"book/l{a.lecture:02d}-ch{n:02d}.md").read_text(encoding="utf-8")
    say = []
    for m, s in re.findall(r"^## .*\{(\d+):(\d\d)\}$", src, re.M):
        if int(m) * 60 + int(s) not in info[n][2]:
            say.append(f"no scene starts at {m}:{s} (fine if you checked that sentence in timeline.json)")
    if re.search(r"^## .*\{[^}]*\}\s*$", src, re.M) and len(re.findall(r"^## .*\{", src, re.M)) != len(re.findall(r"^## .*\{\d+:\d\d\}$", src, re.M)):
        say.append("a heading has a malformed {m:ss}")
    for block in re.findall(r"^```\n(.*?)^```", src, re.M | re.S):
        say += [f"code line of {len(x)} characters (72 fit): {x[:50]}" for x in block.split("\n") if len(x) > 72]
    for u in re.findall(r"\]\((/[^)#]*)", src):
        if u.strip("/") not in links:
            say.append(f"dead link {u}")
    plain = re.sub(r"<pre>.*?</pre>|<code>.*?</code>|<svg.*?</svg>|<annotation.*?</annotation>", "", c.html, flags=re.S)
    plain = re.sub(r"<[^>]+>", " ", plain)
    say += [f"stray markup near: {x!r}" for x in re.findall(r".{0,20}(?:\*\*|\$|:::|`|\{\d).{0,20}", plain)[:5]]
    if src.count(":::exercise") < 3: say.append("fewer than 3 exercises")
    if "## In short" not in src and n != max(info): say.append("no '## In short' section")
    if not re.search(r"^:::(figure|bars|lines)", src, re.M): say.append("no figure")
    print(f"chapter {n}: {c.words} words, {c.figure} figures", *(["ok"] if not say else ["\n  - " + x for x in say]))
    bad += len(say)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *k): super().__init__(*k, directory=str(HERE / "dist"))
    def log_message(self, *k): pass
    def do_GET(self):
        m = re.fullmatch(r"/preview/(\d+)", self.path)
        if m:
            page = f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="/vendor/katex/katex.min.css"><link rel="stylesheet" href="/book.css"><link rel="stylesheet" href="/site.css"><body class="reads"><main><section class="book"><nav></nav><div class="text">{texts[int(m[1])].html}</div></section></main>'.encode()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(page)
        elif self.path in ("/book.css", "/site.css"):
            self.send_response(200); self.send_header("Content-Type", "text/css"); self.end_headers(); self.wfile.write((HERE / "src" / self.path[1:]).read_bytes())
        else:
            super().do_GET()


from PIL import Image
out = Path(a.out).resolve(); (out / "parts").mkdir(parents=True, exist_ok=True)
for f in (out / "parts").glob("*.png"): f.unlink()
server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
subprocess.run(["node", str(HERE / "preview.mjs"), f"http://127.0.0.1:{server.server_port}", str(out), ",".join(map(str, sorted(texts)))], check=True, timeout=170)
for width, cols in ((1366, 2), (390, 5)):
    ims = [Image.open(f).convert("RGB") for f in sorted((out / "parts").glob(f"{width}-*-f*.png"))]
    if not ims: continue
    w, tall, pos = max(i.width for i in ims) + 12, [0] * cols, []
    for i in ims:
        k = tall.index(min(tall)); pos.append((k * w, tall[k])); tall[k] += i.height + 12
    sheet = Image.new("RGB", (cols * w, max(tall)), "#000")
    for i, p in zip(ims, pos): sheet.paste(i, p)
    sheet.save(out / f"figures-{width}.png"); print("saved", out / f"figures-{width}.png", sheet.size)
print("text problems:", bad)
