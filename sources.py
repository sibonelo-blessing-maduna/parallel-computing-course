"""Prints what a written chapter is based on: python sources.py 2 [chapter]. Narration with start times, video length, page address, code files."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def chapters(lecture):
    pages = {int(p.name.split("-")[0]): p.name for p in (ROOT / f"website/dist/lecture-{lecture}").iterdir() if p.is_dir()}
    for d in sorted((ROOT / f"Lecture {lecture:02d}/Video Lecture").glob("ch[0-9][0-9]-*")):
        if d.is_dir():
            n = int(d.name[2:4])
            yield n, d, f"/lecture-{lecture}/{pages[n]}/", json.loads((d / "build/timeline.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    only = int(sys.argv[2]) if len(sys.argv) > 2 else None
    for n, d, url, time in chapters(int(sys.argv[1])):
        if only not in (None, n):
            continue
        start = {s["id"]: s["start"] for s in time["scenes"]}
        print(f"\n##### Chapter {n}  page {url}  video {int(time['total'] // 60)}:{int(time['total'] % 60):02d}\nfolder: {d}")
        print("code files:", ", ".join(sorted(p.name for p in (d / "code").rglob("*") if p.is_file() and p.suffix not in (".exe", ".o", ".s"))) if (d / "code").is_dir() else "none")
        for s in json.loads((d / "scripts.json").read_text(encoding="utf-8"))["scenes"]:
            at = start[s["id"]]
            print(f"[{s['id']} {int(at // 60)}:{int(at % 60):02d}]", " ".join(x["say"] for x in s["lines"]))
