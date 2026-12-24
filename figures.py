"""Draws the diagrams for the written chapters into book/figures/. Run it after changing a drawing: python figures.py
Each diagram is one or more 340-wide panels: side by side on a computer, stacked on a phone."""
import math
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


# 1.1 What is parallel computing?
serial = [box(66 + 31 * i, 60, 29, 34, i + 1, "copper") for i in range(8)]
lanes = [say(16, 87 + 42 * k, f"PE {k}") + box(122, 64 + 42 * k, 40, 34, 2 * k + 1, "teal") + box(164, 64 + 42 * k, 40, 34, 2 * k + 2, "teal") for k in range(4)]
save("l01-ch01-lanes",
     panel("One processing element runs eight instructions in eight steps", 250, "Serial: 8 steps", say(16, 82, "PE 0"), *serial, wire("M66 112H312"), say(66, 134, "time")),
     panel("Four processing elements run the same eight instructions in two steps", 250, "Parallel: 2 steps", box(66, 60, 34, 172, "", "blue"), *lanes, box(226, 60, 34, 172, "", "blue"),
           f'<g transform="translate(88 146) rotate(-90)">{say(0, 0, "hand out", True, "middle")}</g><g transform="translate(248 146) rotate(-90)">{say(0, 0, "collect", True, "middle")}</g>'))
cells = lambda ink: "".join(box(10 + 20 * i, 100, 20, 28, i, ink(i), 11) for i in range(16))
save("l01-ch01-blocks",
     panel("One processing element adds all sixteen elements, one after another", 170, "One processing element", say(170, 66, "PE 0", True, "middle"), wire("M12 88V78H328V88"), cells(lambda i: "copper"), say(170, 154, "16 additions in a row", anchor="middle")),
     panel("Four processing elements add four elements each", 170, "Four processing elements", *[say(50 + 80 * k, 66, f"PE {k}", True, "middle") + wire(f"M{13 + 80 * k} 88V78H{87 + 80 * k}V88") for k in range(4)], cells(lambda i: "teal" if i // 4 % 2 == 0 else "blue"), say(170, 154, "4 additions in a row, on each", anchor="middle")))

# 1.2 The end of the free lunch
stages, shade = "FDXW", ["grey", "blue", "teal", "copper"]
def pipe(step):
    return [say(16, 78 + 38 * k, f"I{k + 1}") + "".join(box(48 + 23 * (k * step + s), 58 + 38 * k, 22, 28, stages[s], shade[s], 12) for s in range(4)) for k in range(3)]
save("l01-ch02-pipeline",
     panel("Without a pipeline three instructions take twelve cycles", 214, "No pipeline: 12 cycles", *pipe(4), wire("M48 180H323"), say(48, 201, "clock cycles")),
     panel("With a pipeline three instructions take six cycles", 214, "Pipeline: 6 cycles", *pipe(1), wire("M48 180H323"), say(48, 201, "clock cycles")))


def trend(W, H):
    L, R, T, B = (52, 128, 30, 34) if W > 500 else (38, 108, 30, 34)
    X = lambda year: L + (year - 1970) / 52 * (W - L - R)
    Y = lambda v: H - B - (math.log10(v) + 1) / 9 * (H - T - B)
    s = "".join(f'<path class="grid" d="M{L} {Y(10 ** p):.1f}H{W - R}"/><text x="{L - 8}" y="{Y(10 ** p) + 5:.1f}" text-anchor="end">10<tspan dy="-6" font-size="11">{p}</tspan></text>' for p in (0, 2, 4, 6, 8))
    s += "".join(f'<text x="{X(y):.1f}" y="{H - 10}" text-anchor="middle">{y}</text>' for y in ((1970, 1980, 1990, 2000, 2010, 2020) if W > 500 else (1970, 1990, 2010)))
    s += wire(f"M{X(2004):.1f} {T}V{H - B}", "#5a5d63") + say(X(2004) - 6, T + 4, "2004", anchor="end")
    for file, colour, at, names in (("transistors", "#c98a52", 4e7, ("Transistors", "(thousands)")), ("frequency", "#3a9f86", 3e3, ("Clock", "(MHz)")), ("cores", "#5b8fd9", 60, ("Cores", ""))):
        pts = [tuple(map(float, l.split()[:2])) for l in (HERE.parent / f"Lecture 01/Video Lecture/ch02-free-lunch/data/{file}.dat").read_text().splitlines() if l.strip() and l[0] != "#"]
        s += f'<path d="{"".join(f"M{X(a):.1f} {Y(b):.1f}h0" for a, b in pts)}" stroke="{colour}" stroke-width="5" stroke-linecap="round" fill="none"/>'
        s += "".join(say(W - R + 14, Y(at) + 18 * k, n, True) for k, n in enumerate(names) if n)
    return f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Transistor counts keep rising from 1971 to 2021, clock frequency flattens around 2004, and core counts rise from then on">{s}</svg>'
(OUT / "l01-ch02-trend.svg").write_text(f'<div class="large">{trend(720, 420)}</div><div class="small">{trend(370, 360)}</div>\n', encoding="utf-8", newline="\n")

# 1.3 The memory wall
def level(y, w, text, ink):
    return box(170 - w / 2, y, w, 34, text, ink)
save("l01-ch03-levels",
     panel("On the chip: core, then level 1, 2 and 3 caches", 262, "On the chip: a few to tens of cycles", level(46, 90, "Core", "copper"), level(98, 150, "L1 data: 48 KB", "teal"), level(150, 210, "L2: 512 KB", "teal"), level(202, 280, "L3: 4 MB, shared", "teal"), *[wire(f"M170 {y}v18") for y in (80, 132, 184)]),
     panel("Off the chip: main memory, about 200 cycles away", 262, "Off the chip: about 200 cycles", box(24, 98, 292, 138, "Main memory (DRAM): gigabytes", "blue"), wire("M170 50V97"), arrow(170, 97), say(184, 74, "L3 misses go here")))

# 1.4 Supercomputers
save("l01-ch04-cluster",
     panel("One node: two processors sharing one memory, and a network card", 250, "One node", box(24, 48, 138, 62, "Processor", "teal"), box(178, 48, 138, 62, "Processor", "teal"), wire("M93 110V132M247 110V132"), box(24, 132, 292, 40, "Shared memory", "blue"), wire("M170 172V194"), box(100, 194, 140, 38, "Network card", "copper")),
     panel("A cluster: four nodes, each with its own memory, joined by an interconnect", 250, "A cluster of nodes", *[box(20 + 77 * k, 48, 69, 46, f"Node {k}", "teal", 14) + box(20 + 77 * k, 100, 69, 36, "Memory", "blue", 13) + wire(f"M{54 + 77 * k} 136V194") for k in range(4)], box(20, 194, 300, 38, "Interconnect", "copper")))

# 1.5 Flynn's taxonomy
def flynn(alt, title, control, pe, data):
    xs = [58, 133, 208, 283]
    one = [170]
    c, p, m = xs if control else one, xs if pe else one, xs if data else one
    s = ""
    for a in p:
        s += wire(f"M{a if control else 170} 86L{a} 118", "#c98a52") + wire(f"M{a if data else 170} 192L{a} 160", "#5b8fd9")
    s += "".join(box(a - 33, 52, 66, 34, "Control", "copper", 13) for a in c) + "".join(box(a - 33, 118, 66, 42, "PE", "teal") for a in p) + "".join(box(a - 33, 192, 66, 34, "Data", "blue", 13) for a in m)
    return panel(alt, 244, title, s)
save("l01-ch05-flynn",
     flynn("SISD: one control unit, one processing element, one data stream", "SISD", 0, 0, 0), flynn("SIMD: one control unit drives four processing elements, each with its own data", "SIMD", 0, 1, 1),
     flynn("MISD: four control units drive four processing elements that share one data stream", "MISD", 1, 1, 0), flynn("MIMD: four control units, four processing elements, four data streams", "MIMD", 1, 1, 1))

# 1.6 Memory organisation
cores = lambda x, n, y=50, w=66, step=77: "".join(box(x + step * k, y, w, 40, f"Core {k}", "teal", 14) for k in range(n))
save("l01-ch06-shared",
     panel("UMA: four cores reach one memory through one connection", 250, "UMA: one distance", cores(21, 4), *[wire(f"M{54 + 77 * k} 90V128") for k in range(4)], wire("M54 128H285M170 128V166"), say(180, 152, "shared connection"), box(21, 166, 298, 52, "One memory", "blue")),
     panel("NUMA: two chips, each with its own nearby memory, joined by a link", 250, "NUMA: near and far", box(16, 50, 128, 56, "Chip 0", "teal"), box(196, 50, 128, 56, "Chip 1", "teal"), wire("M144 78H196", "#c98a52"), say(170, 68, "link", anchor="middle", size=13), box(16, 166, 128, 52, "Memory 0", "blue"), box(196, 166, 128, 52, "Memory 1", "blue"), wire("M80 106V166"), arrow(80, 166),
           wire("M260 106V166", "#c98a52"), arrow(260, 166, "#c98a52"), say(90, 142, "near"), say(250, 142, "far", anchor="end")))
save("l01-ch06-distributed",
     panel("Distributed memory: each processor has its own private memory and they exchange messages", 250, "Distributed memory", *[box(20 + 77 * k, 50, 69, 40, f"P{k}", "teal") + box(20 + 77 * k, 96, 69, 40, "Memory", "blue", 13) + wire(f"M{54 + 77 * k} 136V180") for k in range(4)], box(20, 180, 300, 38, "Network: messages", "copper")),
     panel("A cluster: shared memory inside each node, messages between nodes", 250, "Cluster: both at once", *["".join(box(18 + 160 * n + 36 * k, 50, 32, 32, "C", "teal", 13) for k in range(4)) + wire(f"M{88 + 160 * n} 82V98") + box(18 + 160 * n, 98, 140, 38, f"Node {n} memory", "blue", 14) + wire(f"M{88 + 160 * n} 136V180") for n in range(2)], box(18, 180, 300, 38, "Network: messages", "copper")))
