"""Check the built site: every internal link resolves, and every chapter page is complete. Run: python check.py"""
import re, sys
from pathlib import Path

DIST = Path(__file__).resolve().parent / "dist"
bad, links, chapters = [], 0, 0
for f in DIST.rglob("*.html"):
    text, name = f.read_text(encoding="utf-8"), f.relative_to(DIST).as_posix()
    for url in re.findall(r'(?:href|src)="(/[^"#]*)', text):
        links += 1
        target = DIST / url.strip("/")
        if not (target.is_file() or (target / "index.html").is_file()):
            bad.append(f"{name}: broken link {url}")
    if 'data-video="' in text:
        chapters += 1
        for need in ('id="play"', 'data-t="0"', "<summary>Transcript"):
            if need not in text:
                bad.append(f"{name}: missing {need}")
print(f"{links} internal links, {chapters} chapter pages, {len(bad)} problems")
sys.exit("\n".join(bad) if bad or not chapters else 0)
