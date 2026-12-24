"""Lecture 2 diagrams."""
import math
from figures import *

GREY, TEAL, COPPER, BLUE, FAINT = "#aaa69d", "#3a9f86", "#c98a52", "#5b8fd9", "#4a4d53"


def disc(x, y, text="", ink="teal", r=15, size=13):
    fill, line = INK[ink]
    label = f'<text class="name" x="{x:g}" y="{y + size * .36:g}" text-anchor="middle" font-size="{size}">{text}</text>' if text != "" else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" stroke="{line}"/>{label}'


def line(a, b, ink=GREY, w=2, dash=""):
    return f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" fill="none" stroke="{ink}" stroke-width="{w:g}"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>'


def go(a, b, ink=GREY, back=0, start=0):               # a line from a to b with an arrow head, stopping `back` short of b
    n = math.dist(a, b)
    u, v = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    a, b = (a[0] + u * start, a[1] + v * start), (b[0] - u * back, b[1] - v * back)
    tip = [(b[0] - 8 * u - s * 5 * v, b[1] - 8 * v + s * 5 * u) for s in (1, -1)]
    return line(a, b, ink) + f'<path d="M{tip[0][0]:.1f} {tip[0][1]:.1f}L{b[0]:.1f} {b[1]:.1f}L{tip[1][0]:.1f} {tip[1][1]:.1f}" fill="none" stroke="{ink}" stroke-width="2"/>'


def circle(n, cx, cy, r):                              # n points clockwise from the top
    return [(cx + r * math.sin(2 * math.pi * k / n), cy - r * math.cos(2 * math.pi * k / n)) for k in range(n)]


# 2.1 RAM and PRAM
save("l02-ch01-models",
     panel("RAM: one processor with a program counter and a value register, joined to a row of memory cells", 250, "RAM: one processor", box(24, 44, 292, 78, "", "teal"), say(36, 64, "Processor", True, size=14), box(36, 74, 130, 38, "Program counter", "grey", 13), box(174, 74, 130, 38, "Value register", "grey", 13),
           go((170, 122), (170, 170), start=0), say(182, 151, "one step, any cell"), *[box(24 + 42 * k, 170, 40, 38, t, "blue", 14) for k, t in enumerate(["m0", "m1", "m2", "m3", "m4", "m5", "…"])], say(170, 231, "Memory: program and data", anchor="middle", size=14)),
     panel("PRAM: p processors, each joined directly to one shared memory", 250, "PRAM: p processors", *[box(20 + 62 * k, 60, 54, 44, t, "teal") + go((47 + 62 * k, 104), (47 + 62 * k, 170)) for k, t in enumerate(["P1", "P2", "P3"])], say(224, 88, "…", True, "middle", 20), box(262, 60, 58, 44, "Pp", "teal"), go((291, 104), (291, 170)),
           box(20, 170, 300, 52, "One shared memory", "blue")))
nums, tree = [3, 1, 4, 1, 5, 9, 2, 6], [[4, 5, 14, 8], [9, 22], [31]]
cx = lambda k: 84 + 32 * k
run = [sum(nums[:k + 1]) for k in range(8)]
left = [box(cx(k) - 14, 50, 28, 30, v, "blue", 14) for k, v in enumerate(nums)] + [say(16, 70, "Data", size=14), say(16, 146, "Total", size=14), say(16, 186, "Step", size=14)]
left += [line((cx(k), 80), (cx(k), 126)) + box(cx(k) - 14, 126, 28, 30, run[k], "copper", 14) + say(cx(k), 186, k, anchor="middle", size=14) for k in range(1, 8)]
left += [line((cx(0), 80), (cx(0), 141)), line((cx(0), 141), (cx(1) - 14, 141))]
right = [box(cx(k) - 14, 50, 28, 30, v, "blue", 14) for k, v in enumerate(nums)] + [say(16, 70, "Data", size=14)]
at = [cx(k) for k in range(8)]
y = 50
for s, row in enumerate(tree):
    up = [(at[2 * k] + at[2 * k + 1]) / 2 for k in range(len(row))]
    for k, v in enumerate(row):
        right += [line((at[2 * k + j], y + 30), (up[k] + (-7 if j == 0 else 7), y + 58)) for j in (0, 1)] + [box(up[k] - 14, y + 58, 28, 30, v, "teal", 14)]
    right.append(say(16, y + 78, f"Step {s + 1}", size=14))
    at, y = up, y + 58
save("l02-ch01-sum", panel("The RAM adds eight numbers one at a time: running totals 4, 8, 9, 14, 23, 25, 31 in seven steps", 270, "RAM: 7 steps", *left),
     panel("The PRAM adds pairs: 4, 5, 14, 8, then 9 and 22, then 31, in three steps", 270, "PRAM: 3 steps", *right))

# 2.2 PRAM conflicts
def two(t0, t1, cell, up=False, note="", ink="copper"):
    s = box(24, 48, 124, 38, t0, "teal", 14) + box(192, 48, 124, 38, t1, "teal", 14) + box(120, 134, 100, 38, cell, ink)
    for a, b in (((86, 86), (146, 134)), ((254, 86), (194, 134))):
        s += go(b, a, BLUE) if up else go(a, b, COPPER)
    return s + (say(170, 198, note, anchor="middle", size=14) if note else "")
save("l02-ch02-cases",
     panel("Two processors read a cell holding 4 and both receive 4", 216, "Reading together", two("P0 reads 4", "P1 reads 4", "4", True, "The cell does not change", "blue")),
     panel("P0 writes 5 and P1 writes 7 to one cell in the same step, so the result is unclear", 216, "Writing together", two("P0 writes 5", "P1 writes 7", "5 or 7?", False, "P1 last leaves 7, P0 last leaves 5")))
save("l02-ch02-rules",
     panel("Consistent: both processors write 7, so the cell holds 7", 216, "Consistent", two("P0 writes 7", "P1 writes 7", "7", note="Allowed only if the values match")),
     panel("Abstract: P0 writes 5, P1 writes 7, the cell holds one of them", 216, "Abstract", two("P0 writes 5", "P1 writes 7", "5 or 7", note="One succeeds, you cannot tell which")),
     panel("Priority: P0 has the higher priority, so its value 5 is stored", 216, "Priority", two("P0 writes 5", "P1 writes 7", "5", note="P0 ranks above P1 in this example")),
     panel("Fusion with sum: 5 and 7 are combined and 12 is stored", 216, "Fusion, with sum", two("P0 writes 5", "P1 writes 7", "12", note="5 + 7 is stored in one step")))

# 2.3 LMM and MMM
xs = [24, 96, 168, 256]
names = ["P1", "P2", "P3", "Pp"]
save("l02-ch03-models",
     panel("LMM: every processor has its own local memory, and a network joins the processors", 262, "LMM: local memory", *[box(x, 46, 60, 40, "M" + n[1], "blue") + line((x + 30, 86), (x + 30, 108)) + box(x, 108, 60, 40, n, "teal") + line((x + 30, 148), (x + 30, 196)) for x, n in zip(xs, names)], say(242, 132, "…", True, "middle", 18), box(24, 196, 292, 42, "Interconnection network", "copper")),
     panel("MMM: processors on one side of the network and memory modules M1 to Mm on the other", 262, "MMM: memory modules", *[box(x, 46, 60, 40, n, "teal") + line((x + 30, 86), (x + 30, 122)) for x, n in zip(xs, names)], say(242, 70, "…", True, "middle", 18), box(24, 122, 292, 42, "Interconnection network", "copper"),
           *[line((x + 34, 164), (x + 34, 198)) + box(x, 198, 68, 40, t, "blue") for x, t in ((40, "M1"), (130, "M2"), (232, "Mm"))], say(215, 222, "…", True, "middle", 18)))
save("l02-ch03-remote",
     panel("Local read: rank 0 reads x from its own memory in one operation", 236, "Local read", box(110, 50, 120, 44, "Rank 0", "teal"), go((170, 160), (170, 94), BLUE), say(182, 132, "read x"), box(80, 160, 180, 44, "Its memory: x = 0", "blue")),
     panel("Remote fetch: rank 0 sends a request, rank 3 reads its own memory, and sends 300 back", 236, "Remote fetch", box(18, 50, 84, 60, "Rank 0", "teal"), box(238, 50, 84, 60, "Rank 3", "teal"), go((102, 66), (238, 66), COPPER), say(170, 58, "1. request", anchor="middle", size=14), go((238, 96), (102, 96), COPPER), say(170, 115, "3. reply: 300", anchor="middle", size=14),
           go((280, 160), (280, 110), BLUE), say(268, 142, "2. read x", anchor="end", size=14), box(214, 160, 108, 44, "x = 300", "blue"), box(18, 160, 84, 44, "x = 0", "blue"), line((60, 110), (60, 160))))

# 2.4 Properties of a network
hexa = {0: (62, 118), 1: (116, 58), 2: (224, 58), 3: (278, 118), 4: (224, 178), 5: (116, 178)}
links = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (0, 5), (0, 3)]
def net(text, ink, hot=(), gone=()):
    s = "".join(line(hexa[a], hexa[b], COPPER if (a, b) in hot else GREY, 4 if (a, b) in hot else 2) for a, b in links if (a, b) not in gone)
    return s + "".join(disc(*hexa[k], text(k), ink(k), 17, 15) for k in hexa)
hops1 = [1, 0, 1, 2, 3, 2]
save("l02-ch04-network",
     panel("Six nodes in a hexagon, 0 to 5, with one extra link between 0 and 3", 236, "Six nodes, seven links", net(lambda k: k, lambda k: "copper" if k in (0, 3) else "teal"), say(170, 220, "Nodes 0 and 3: degree 3. Others: 2", anchor="middle", size=14)),
     panel("The same network showing hops from node 1: node 1 is 0, nodes 0 and 2 are 1, nodes 3 and 5 are 2, node 4 is 3", 236, "Hops from node 1", net(lambda k: hops1[k], lambda k: ["copper", "teal", "blue", "grey"][hops1[k]]), say(170, 220, "0 marks node 1. 3 marks node 4", anchor="middle", size=14)))
def path(alt, title, hot, gone=()):
    on = {k for e in hot for k in e}
    return panel(alt, 214, title, net(lambda k: k, lambda k: "copper" if k in (1, 4) else "teal" if k in on else "grey", hot, gone))
save("l02-ch04-paths",
     path("Path from node 1 to node 4 through 0 and 3", "1, 0, 3, 4", [(0, 1), (0, 3), (3, 4)]), path("Path from node 1 to node 4 through 2 and 3", "1, 2, 3, 4", [(1, 2), (2, 3), (3, 4)]),
     path("Path from node 1 to node 4 through 0 and 5", "1, 0, 5, 4", [(0, 1), (0, 5), (4, 5)]), path("With the link between 0 and 1 broken, the path through 2 and 3 remains", "Link 0–1 broken: 1, 2, 3, 4", [(1, 2), (2, 3), (3, 4)], [(0, 1)]))
pts = circle(16, 170, 158, 106)
hops = [min(k, 16 - k) for k in range(16)]
save("l02-ch04-ring16",
     panel("Ring of sixteen nodes labelled with hops from node 0: up to 8 on the opposite side", 290, "Hops from node 0", *[line(pts[k], pts[(k + 1) % 16]) for k in range(16)], *[disc(*pts[k], hops[k], "copper" if k in (0, 8) else "teal", 15, 14) for k in range(16)], say(170, 150, "Node 0 is at the top,", anchor="middle", size=14), say(170, 170, "node 8 at the bottom", anchor="middle", size=14)),
     panel("Number of nodes at each distance: two nodes at every distance from 1 to 7 and one node at distance 8", 290, "How many nodes at each distance", *[box(34 + 35 * k, 210 - (60 if k == 7 else 120), 28, 60 if k == 7 else 120, "", "copper" if k == 7 else "teal") + say(48 + 35 * k, 80 if k < 7 else 140, 1 if k == 7 else 2, True, "middle") + say(48 + 35 * k, 232, k + 1, anchor="middle") for k in range(8)], wire("M28 210H314"), say(170, 262, "hops from node 0", anchor="middle")))

# 2.5 Bisection width, fully connected, crossbar
ring8 = circle(8, 170, 144, 88)
def cut(half):
    s = "".join(line(ring8[k], ring8[(k + 1) % 8], *((COPPER, 4) if (k in half) != ((k + 1) % 8 in half) else (GREY, 2))) for k in range(8))
    return s + "".join(disc(*ring8[k], k, "teal" if k in half else "blue", 16, 15) for k in range(8))
save("l02-ch05-cuts",
     panel("Ring of eight split into 0 to 3 and 4 to 7: two links cross", 262, "Best split: 2 links cross", cut({0, 1, 2, 3}), line((130, 48), (210, 240), "#e8e4da", 2, "5 5")),
     panel("Ring of eight split into 0, 2, 3, 5 and 1, 4, 6, 7: six links cross", 262, "Poor split: 6 links cross", cut({0, 2, 3, 5})))
side = [(94 if k < 4 else 246, 58 + 54 * (k % 4)) for k in range(8)]
side = [(k_x + (0 if i % 4 in (0, 3) else (-38 if i < 4 else 38)), k_y) for i, (k_x, k_y) in enumerate(side)]
save("l02-ch05-extremes",
     panel("Fully connected network of eight nodes in two halves of four; sixteen of the twenty-eight links cross between the halves", 270, "Fully connected: 28 links", *[line(side[a], side[b], *((COPPER, 1.5) if (a < 4) != (b < 4) else (GREY, 1.5))) for a in range(8) for b in range(a)], *[disc(*side[k], k, "teal" if k < 4 else "blue", 15, 14) for k in range(8)], say(170, 258, "16 links cross the middle", anchor="middle", size=14)),
     panel("Crossbar with four processors and four memories; P0 is connected to M2, P1 to M0, P2 to M3 and P3 to M1", 270, "Crossbar: 4 × 4 = 16 switches", *[line((62, 70 + 44 * r), (300, 70 + 44 * r)) + box(16, 54 + 44 * r, 46, 32, f"P{r}", "teal", 14) for r in range(4)], *[line((96 + 60 * c, 70), (96 + 60 * c, 224)) + box(73 + 60 * c, 224, 46, 32, f"M{c}", "blue", 14) for c in range(4)],
           *[f'<rect x="{88 + 60 * c}" y="{62 + 44 * r}" width="16" height="16" rx="3" fill="{COPPER if [2, 0, 3, 1][r] == c else "#26282c"}" stroke="{COPPER if [2, 0, 3, 1][r] == c else GREY}"/>' for r in range(4) for c in range(4)]))

# 2.6 Bus and ring
px = [30 + 40 * k for k in range(8)]
save("l02-ch06-bus",
     panel("Bus: eight nodes attached to one shared line; node 2 sends and every node hears it", 190, "Shared bus", *[line((x, 88), (x, 130), COPPER if k == 2 else GREY) + disc(x, 74, k, "copper" if k == 2 else "teal", 15, 14) for k, x in enumerate(px)], line((18, 130), (322, 130), COPPER, 5), say(170, 164, "Node 2 sends. Every node hears it", anchor="middle", size=14)),
     panel("Chain: eight nodes in a row joined by seven links", 190, "Chain: 7 links", *[line((x + 15, 74), (x + 25, 74), COPPER, 3) for x in px[:-1]], *[disc(x, 74, k, "teal", 15, 14) for k, x in enumerate(px)], say(170, 130, "Node 0 to node 7 takes 7 hops", anchor="middle", size=14)))
r4 = circle(4, 170, 150, 82)
def around(a, b, text, tx, ty, anchor):
    return go(a, b, COPPER, 27, 26) + say(tx, ty, text, True, anchor)
save("l02-ch06-ring",
     panel("Ring of eight nodes; node 0 is linked to nodes 1 and 7", 268, "Ring of 8: node 0 meets 1 and 7", *[line(ring8[k], ring8[(k + 1) % 8], *((COPPER, 4) if k in (0, 7) else (GREY, 2))) for k in range(8)], *[disc(*ring8[k], k, "copper" if k == 0 else "teal", 16, 15) for k in range(8)], say(170, 122, "right: (i + 1) mod 8", anchor="middle", size=13), say(170, 178, "left: (i − 1 + 8) mod 8", anchor="middle", size=13)),
     panel("Token passed around four ranks: rank 0 sends 0, rank 1 sends 1, rank 2 sends 3, rank 3 sends 6 back to rank 0", 268, "One lap of the token", *[disc(*r4[k], f"{k}", "copper" if k == 0 else "teal", 24, 17) for k in range(4)], around(r4[0], r4[1], "0", 226, 102, "start"), around(r4[1], r4[2], "1", 226, 208, "start"), around(r4[2], r4[3], "3", 114, 208, "end"), around(r4[3], r4[0], "6", 114, 102, "end"), say(170, 146, "Arrows show", anchor="middle", size=13), say(170, 164, "the token", anchor="middle", size=13)))

# 2.7 Mesh and torus
gx, gy = lambda c: 77 + 62 * c, lambda r: 82 + 58 * r
def grid(text, ink, wrap=False, cutcol=None, hot=()):
    s = ""
    for r in range(4):
        for c in range(4):
            i = 4 * r + c
            if c < 3: s += line((gx(c), gy(r)), (gx(c + 1), gy(r)), *((COPPER, 4) if cutcol == c or (i, i + 1) in hot else (GREY, 2)))
            if r < 3: s += line((gx(c), gy(r)), (gx(c), gy(r + 1)), *((COPPER, 4) if (i, i + 4) in hot else (GREY, 2)))
    if wrap:
        for k in range(4):
            q = COPPER if cutcol is not None else GREY
            s += f'<path d="M{gx(0) + 10} {gy(k) - 10}C{gx(0) + 32} {gy(k) - 30} {gx(3) - 32} {gy(k) - 30} {gx(3) - 10} {gy(k) - 10}" fill="none" stroke="{q}" stroke-width="{3 if cutcol is not None else 2}"/>'
            s += f'<path d="M{gx(k) + 10} {gy(0) + 10}C{gx(k) + 32} {gy(0) + 32} {gx(k) + 32} {gy(3) - 32} {gx(k) + 10} {gy(3) - 10}" fill="none" stroke="{GREY}" stroke-width="2"/>'
    if cutcol is not None:
        s += line((gx(1) + 38, 44), (gx(1) + 38, 280), "#e8e4da", 2, "5 5")
    return s + "".join(disc(gx(c), gy(r), text(4 * r + c), ink(4 * r + c), 14, 13) for r in range(4) for c in range(4))
halves = lambda i: "teal" if i % 4 < 2 else "blue"
save("l02-ch07-grids",
     panel("Four by four mesh, nodes 0 to 15 in rows; the cut down the middle crosses four links", 292, "Mesh: 24 links, 4 cross the cut", grid(lambda i: i, halves, cutcol=1)),
     panel("Four by four torus: every row and column has a wrap-around link; the cut crosses eight links", 292, "Torus: 32 links, 8 cross the cut", grid(lambda i: i, halves, True, 1)))
mesh = lambda i: i // 4 + i % 4
tor = lambda i: min(i // 4, 4 - i // 4) + min(i % 4, 4 - i % 4)
save("l02-ch07-hops",
     panel("Mesh with hops from the top left corner: the opposite corner is six hops away, along the top row and down the right side", 292, "Mesh: the far corner is 6 hops", grid(mesh, lambda i: "copper" if i in (0, 15) else "teal", hot={(0, 1), (1, 2), (2, 3), (3, 7), (7, 11), (11, 15)})),
     panel("Torus with hops from the top left corner: the farthest node is four hops away, in row 2, column 2", 292, "Torus: the farthest node is 4 hops", grid(tor, lambda i: "copper" if i in (0, 10) else "teal", True)))
q3 = lambda x, y, z: (62 + 72 * x + 30 * z, 226 - 58 * y - 20 * z)
def cube3(focus, wrap):
    s = ""
    for x in range(3):
        for y in range(3):
            for z in range(3):
                for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
                    b = (x + d[0], y + d[1], z + d[2])
                    if max(b) < 3 and focus not in ((x, y, z), b): s += line(q3(x, y, z), q3(*b), FAINT, 1.5)
    near = [tuple(focus[j] + (e if j == k else 0) for j in range(3)) for k in range(3) for e in (1, -1)]
    s += "".join(line(q3(*focus), q3(*b), COPPER, 3) for b in near if 0 <= min(b) and max(b) < 3)
    nears = {b for b in near if 0 <= min(b) and max(b) < 3}
    if wrap:
        for far, bend in (((2, 0, 0), (0, 40)), ((0, 2, 0), (-36, 0)), ((0, 0, 2), (30, 26))):
            a, b = q3(*focus), q3(*far)
            s += f'<path d="M{a[0]} {a[1]}Q{(a[0] + b[0]) / 2 + bend[0]} {(a[1] + b[1]) / 2 + bend[1]} {b[0]} {b[1]}" fill="none" stroke="{BLUE}" stroke-width="3" stroke-dasharray="6 4"/>'
            nears.add(far)
    return s + "".join(disc(*q3(x, y, z), "", "copper" if (x, y, z) == focus else "teal" if (x, y, z) in nears else "grey", 7) for z in (2, 1, 0) for y in range(3) for x in range(3))
save("l02-ch07-cube",
     panel("3D mesh of 27 nodes; the node in the centre has six neighbours", 284, "3D mesh: the centre has 6 links", cube3((1, 1, 1), False), say(170, 266, "Neighbours are teal", anchor="middle", size=14)),
     panel("3D torus of 27 nodes, showing one corner: three mesh links and three wrap-around links", 284, "3D torus: a corner has 6 links too", cube3((0, 0, 0), True), say(170, 266, "Wrap-around links are blue", anchor="middle", size=14)))

# 2.8 Hypercube
tag = lambda p, t, ink="teal": box(p[0] - 5 - 4 * len(t), p[1] - 11, 10 + 8 * len(t), 22, t, ink, 13)
bits = lambda i, d: format(i, f"0{d}b")
one, sq = {0: (54, 100), 1: (54, 200)}, {0: (160, 100), 1: (160, 200), 2: (286, 100), 3: (286, 200)}
cube = {i: (60 + 146 * (i >> 1 & 1) + 72 * (i >> 2), 118 + 102 * (i & 1) - 48 * (i >> 2)) for i in range(8)}
save("l02-ch08-build",
     panel("A 1-D hypercube is two linked nodes, 0 and 1. A 2-D hypercube is a square with labels 00, 01, 11 and 10", 252, "One and two dimensions", line(one[0], one[1]), *[tag(one[k], bits(k, 1)) for k in one], *[line(sq[a], sq[b]) for a, b in ((0, 1), (2, 3))], *[line(sq[a], sq[b], COPPER, 3) for a, b in ((0, 2), (1, 3))], *[tag(sq[k], bits(k, 2)) for k in sq], say(54, 238, "1-D", anchor="middle", size=14), say(223, 238, "2-D", anchor="middle", size=14)),
     panel("A 3-D hypercube is a cube: two squares, labelled 0xx and 1xx, with four links joining twins", 252, "Three dimensions", *[line(cube[i], cube[i ^ 1 << k], *((COPPER, 3) if k == 2 else (GREY, 2))) for i in range(8) for k in range(3) if not i >> k & 1], *[tag(cube[i], bits(i, 3), "blue" if i > 3 else "teal") for i in range(8)]))
# offsets chosen so that no link passes through the label of a third node
four = {i: (46 + 140 * (i >> 1 & 1) + 48 * (i >> 2 & 1) + 60 * (i >> 3), 98 + 76 * (i & 1) - 34 * (i >> 2 & 1) + 140 * (i >> 3)) for i in range(16)}
def tess(route):
    s = ""
    for faint in (True, False):
        for i in range(16):
            for k in range(4):
                if not i >> k & 1:
                    e = (i, i ^ 1 << k)
                    hot = e in route if route else k == 3
                    if hot != faint: s += line(four[e[0]], four[e[1]], COPPER if hot else FAINT if route else GREY, (4 if route else 1.5) if hot else 1.5)
    on = {k for e in route for k in e}
    return s + "".join(tag(four[i], bits(i, 4), ("copper" if i in on else "grey") if route else ("blue" if i > 7 else "teal")) for i in range(16))
save("l02-ch08-four",
     panel("4-D hypercube: a cube with labels 0xxx above and a cube with labels 1xxx below, joined by eight links between twins", 340, "Four dimensions: two cubes", tess([])),
     panel("Route from 0000 to 1011 through 0001 and 0011", 340, "Route: 0000, 0001, 0011, 1011", tess([(0, 1), (1, 3), (3, 11)])))

# 2.9 Multistage networks and fat trees
def switch(cross):
    s = box(110, 54, 120, 104, "", "grey") + "".join(say(44, 87 + 48 * k, "ab"[k], True, "middle", 16) + say(296, 87 + 48 * k, "ab"[k ^ cross], True, "middle", 16) for k in (0, 1))
    return s + "".join(line((58, 82 + 48 * k), (120, 82 + 48 * k), c, 3) + line((120, 82 + 48 * k), (220, 82 + 48 * (k ^ cross)), c, 3) + line((220, 82 + 48 * (k ^ cross)), (282, 82 + 48 * (k ^ cross)), c, 3) for k, c in ((0, TEAL), (1, COPPER)))
save("l02-ch09-switch", panel("Straight setting: input a leaves at the top, input b at the bottom", 180, "Straight", switch(0)), panel("Crossed setting: input a leaves at the bottom, input b at the top", 180, "Crossed", switch(1)))
bx, by = lambda c: 34 + 39 * c, lambda s: 104 + 68 * s
def fly(paths):
    s, use = "", {}
    for src, dst, ink in paths:
        c = src
        for k in range(3):
            b = 4 >> k
            n = (c & ~b) | (dst & b)
            use[(k, c, n)] = "#e0685a" if (k, c, n) in use else ink
            c = n
    for k in range(3):
        for c in range(8):
            for n in (c, c ^ (4 >> k)):
                if (k, c, n) not in use: s += line((bx(c), by(k) + 10), (bx(n), by(k + 1) - 10), FAINT, 1.5)
    s += "".join(line((bx(c), by(k) + 10), (bx(n), by(k + 1) - 10), i, 4) for (k, c, n), i in use.items())
    ends = {("P", a): i for a, _, i in paths} | {("M", b): i for _, b, i in paths}
    ink = {TEAL: "teal", COPPER: "copper"}
    for c in range(8):
        s += line((bx(c), 76), (bx(c), by(0) - 10), ends.get(("P", c), FAINT), 4 if ("P", c) in ends else 1.5) + line((bx(c), by(3) + 10), (bx(c), 336), ends.get(("M", c), FAINT), 4 if ("M", c) in ends else 1.5)
        s += box(bx(c) - 16, 50, 32, 26, f"P{c}", ink.get(ends.get(("P", c)), "grey"), 13) + box(bx(c) - 16, 336, 32, 26, f"M{c}", ink.get(ends.get(("M", c)), "grey"), 13)
        s += "".join(f'<rect x="{bx(c) - 10}" y="{by(k) - 10}" width="20" height="20" rx="4" fill="#26282c" stroke="{GREY}"/>' for k in range(4))
    return s
save("l02-ch09-stages",
     panel("Four stages of eight switches. The request from P3 to M6 crosses to column 7, goes straight, then crosses to column 6", 378, "One request: P3 to M6", fly([(3, 6, COPPER)])),
     panel("Requests from P0 to M0 and from P4 to M1 both need the wire in column 0 between stages 2 and 3", 378, "Blocked: P0 to M0, P4 to M1", fly([(0, 0, TEAL), (4, 1, COPPER)])))
def leaves(fat):
    lx, s, ys = [27.5 + 19 * k for k in range(16)], "", [222, 178, 134, 94, 56]
    levels = [lx]
    while len(levels[-1]) > 1: levels.append([(levels[-1][k] + levels[-1][k + 1]) / 2 for k in range(0, len(levels[-1]), 2)])
    for h in range(4):
        s += "".join(line((x, ys[h]), (levels[h + 1][k // 2], ys[h + 1]), COPPER if h == 3 else GREY, [1.5, 3, 6, 12][h] if fat else 2) for k, x in enumerate(levels[h]))
    s += "".join(box(x - 7, ys[0] - 7, 14, 14, "", "teal") for x in lx)
    s += "".join(box(x - 9 - (3 * h if fat else 0), ys[h] - 8, 18 + (6 * h if fat else 0), 16, "", "blue") for h in range(1, 5) for x in levels[h])
    return s
save("l02-ch09-trees",
     panel("Plain binary tree with sixteen processors as leaves and fifteen switches; every link is equally thick", 262, "Plain tree: 1 channel per link", leaves(False), say(170, 250, "16 processors", anchor="middle", size=14)),
     panel("Fat tree with sixteen processors; links hold 1, 2, 4 and 8 channels from the leaves to the root", 262, "Fat tree: 1, 2, 4, 8 channels", leaves(True), say(170, 250, "16 processors", anchor="middle", size=14)))


# 2.10 Recap: cost against distance, measured with topo.c at p = 64
def trade(W, H):
    big = W > 500
    L, R, T, B = (56, 40, 40, 58) if big else (42, 26, 40, 56)
    X = lambda v: L + (math.log2(v) - 5.5) / 6 * (W - L - R)
    Y = lambda v: H - B - v / 70 * (H - T - B)
    s = "".join(f'<path class="grid" d="M{L} {Y(t):.1f}H{W - R}"/><text x="{L - 10}" y="{Y(t) + 5:.1f}" text-anchor="end">{t}</text>' for t in (0, 20, 40, 60))
    s += "".join(f'<text x="{X(v):.1f}" y="{H - B + 24}" text-anchor="middle">{v:,}</text>' for v in (64, 128, 256, 512, 1024, 2048) if big or v in (64, 256, 1024))
    s += f'<text x="{(L + W - R) / 2}" y="{H - 8}" text-anchor="middle">Cost: number of links</text><text x="0" y="16">Diameter (hops)</text>'
    for name, v, d, ink, dx, dy, anchor in (("Chain", 63, 63, "copper", 12, 5, "start"), ("Ring", 64, 32, "copper", 12, 5, "start"), ("2D mesh", 112, 14, "teal", 0, -14, "middle"), ("2D torus", 128, 8, "teal", -10, 22, "middle"), ("Hypercube", 192, 6, "blue", -4, -14, "start"), ("connected", 2016, 1, "copper", 8, -14, "end")):
        s += f'<circle cx="{X(v):.1f}" cy="{Y(d):.1f}" r="6" fill="{dict(copper=COPPER, teal=TEAL, blue=BLUE)[ink]}"/><text class="name" x="{X(v) + dx:.1f}" y="{Y(d) + dy:.1f}" text-anchor="{anchor}">{name}</text>'
    s += f'<text class="name" x="{X(2016) + 8:.1f}" y="{Y(1) - 32:.1f}" text-anchor="end">Fully</text>'
    return f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Diameter against number of links for six networks of 64 nodes. The chain has few links and a long diameter, the fully connected network the reverse">{s}</svg>'
(OUT / "l02-ch10-trade.svg").write_text(f'<div class="large">{trade(720, 400)}</div><div class="small">{trade(370, 360)}</div>\n', encoding="utf-8", newline="\n")
