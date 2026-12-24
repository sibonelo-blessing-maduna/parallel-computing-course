"""Lecture 8 diagrams."""
import math
from figures import *

TEAL, COPPER, BLUE, GREY = "#3a9f86", "#c98a52", "#5b8fd9", "#5a5d63"
mid = lambda x, y, text, name=False, size=15: say(x, y, text, name, "middle", size)
dash = lambda d, ink=GREY: f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="2" stroke-dasharray="4 4"/>'


def tip(x, y, angle, ink="#aaa69d"):                  # an arrow head whose tip is at x, y; 0 points right, 90 down
    a = [(x + 9 * math.cos(math.radians(angle + s)), y + 9 * math.sin(math.radians(angle + s))) for s in (148, 212)]
    return wire(f"M{a[0][0]:.1f} {a[0][1]:.1f}L{x:.1f} {y:.1f}L{a[1][0]:.1f} {a[1][1]:.1f}", ink)


def line(x1, y1, x2, y2, ink="#aaa69d"):              # a straight arrow
    return wire(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}", ink) + tip(x2, y2, math.degrees(math.atan2(y2 - y1, x2 - x1)), ink)


COL = lambda k: 51.5 + 79 * k                         # four columns, one per rank
heads = "".join(mid(COL(k), 56, f"rank {k}", size=13) for k in range(4))
def four(y, texts, inks, size=14, h=36):
    return "".join(box(COL(k) - 35.5, y, 71, h, t, i, size) for k, (t, i) in enumerate(zip(texts, inks)))

# 8.1 Blocking and non-blocking
def late(title, alt, first):
    s = say(16, 75, "Rank 0", True, size=13) + say(16, 125, "Rank 1", True, size=13) + box(70, 104, 200, 32, "one second late", "grey", 14) + box(270, 104, 44, 32, "Recv", "teal", 13)
    return panel(alt, 186, title, s, first, wire("M70 148H314"), mid(74, 168, "0", size=13), mid(270, 168, "1 second", size=13))
save("l08-ch01-late",
     late("MPI_Send, 4 MB", "Rank 0 stays in MPI_Send for about one second, until rank 1 receives", box(70, 54, 202, 32, "held in MPI_Send", "copper", 14)),
     late("MPI_Isend, 4 MB", "MPI_Isend returns at once, rank 0 can wait or do other work for one second, and MPI_Wait ends when rank 1 receives", box(70, 54, 6, 32, "", "copper") + box(76, 54, 196, 32, "MPI_Wait, or other work", "blue", 14)))
def reuse(title, alt, copied):
    s = mid(66, 58, "your buffer", size=13) + mid(274, 58, "receiver", size=13) + (mid(170, 58, "MPI's copy", size=13) if copied else "")
    s += box(20, 68, 92, 32, "1 1 1", "teal") + box(20, 120, 92, 32, "2 2 2", "copper") + mid(66, 114, "overwrite", size=12)
    if copied:
        s += line(112, 84, 126, 84) + box(128, 68, 84, 32, "1 1 1", "teal") + wire("M170 100V188H226") + tip(227, 188, 0) + box(228, 172, 92, 32, "1 1 1", "teal")
    else:
        s += wire("M66 152V188H226") + tip(227, 188, 0) + box(228, 172, 92, 32, "2 2 2", "copper")
    return panel(alt, 238, title, s, say(16, 228, "time runs down", size=13))
save("l08-ch01-reuse",
     reuse("100 ints: copied at once", "The library copies the ones during MPI_Isend, the buffer is overwritten with twos, and the receiver gets the ones", True),
     reuse("1,000,000 ints: read later", "The buffer is overwritten with twos before the library reads it, so the receiver gets the twos", False))

# 8.2 Deadlock and safety
def tags(title, alt, big):
    L, R = ("Send a, tag 1", "Send b, tag 2"), ("Recv b, tag 2", "Recv a, tag 1")
    s = mid(76, 60, "Rank 0", True) + mid(264, 60, "Rank 1", True)
    for i in (0, 1):
        s += box(16, 72 + 76 * i, 120, 38, L[i], "copper" if big and i == 0 else "grey" if big else "teal", 14) + box(204, 72 + 76 * i, 120, 38, R[i], "copper" if big and i == 0 else "grey" if big else "teal", 14)
    if big:
        s += line(136, 96, 202, 160, COPPER) + line(204, 96, 138, 160, COPPER) + mid(170, 214, "an arrow means: waits for", size=13)
    else:
        s += line(136, 96, 202, 160) + line(136, 160, 202, 96) + mid(170, 214, "an arrow means: message goes to", size=13)
    return panel(alt, 230, title, s)
save("l08-ch02-tags",
     tags("Buffered: both messages arrive", "Rank 0 sends a with tag 1 and b with tag 2. Rank 1 receives b first and then a. Both messages arrive", False),
     tags("Not buffered: both ranks wait", "Rank 0 waits in its first send for the second receive of rank 1. Rank 1 waits in its first receive for the second send of rank 0", True))
SQ = lambda k: 46 + 84 * k
def ranks(y, inks, h=40):
    return "".join(box(SQ(k) - 26, y, 52, h, k, inks[k], 18) for k in range(4))
def wrap(y, back, ink="#aaa69d"):                     # between rank 3 and rank 0, under the boxes
    a, b = (SQ(0), SQ(3)) if back else (SQ(3), SQ(0))
    return wire(f"M{a} {y}V{y + 24}H{b}V{y + 2}", ink) + tip(b, y + 1, 270, ink)
def step(title, alt, senders):
    words = "".join(mid(SQ(k), 60, "sends" if k in senders else "receives", size=13) for k in range(4))
    s = ranks(72, ["copper" if k in senders else "teal" for k in range(4)])
    s += "".join(line(SQ(k) + 26, 92, SQ(k + 1) - 28, 92) for k in senders if k < 3) + (wrap(112, False) if 3 in senders else "")
    return panel(alt, 158, title, words, s)
save("l08-ch02-evenodd", step("Step 1: even ranks send", "Rank 0 sends to rank 1 and rank 2 sends to rank 3", (0, 2)), step("Step 2: odd ranks send", "Rank 1 sends to rank 2 and rank 3 sends to rank 0", (1, 3)))

# 8.3 Isend and Irecv
def around(title, alt, back, name, got):
    s = ranks(52, ["teal"] * 4) + wrap(92, back)
    s += "".join(line(SQ(k + 1) - 26, 72, SQ(k) + 28, 72) if back else line(SQ(k) + 26, 72, SQ(k + 1) - 28, 72) for k in range(3))
    return panel(alt, 218, title, s, say(20, 148, f"{name} after MPI_Waitall", size=13), *[box(SQ(k) - 26, 160, 52, 36, got[k], "copper", 16) for k in range(4)])
save("l08-ch03-ring",
     around("Tag 1: to the next rank", "Each rank sends its number to the next rank, so buf[0] holds 3, 0, 1, 2 on ranks 0 to 3", False, "buf[0]", (3, 0, 1, 2)),
     around("Tag 2: to the previous rank", "Each rank sends its number to the previous rank, so buf[1] holds 1, 2, 3, 0 on ranks 0 to 3", True, "buf[1]", (1, 2, 3, 0)))
save("l08-ch03-overlap",
     panel("One after the other: the message and then the work, so the times add up", 166, "One after the other", box(24, 56, 140, 36, "message", "copper"), box(164, 56, 126, 36, "work", "teal"), wire("M24 112V124H290V112"), mid(157, 146, "message + work", size=14)),
     panel("Ideal overlap: message and work at the same time, so only the longer one counts", 166, "Ideal overlap", box(24, 46, 140, 28, "message", "copper"), box(24, 78, 126, 28, "work", "teal"), wire("M24 112V124H164V112"), say(24, 146, "the longer of the two", size=14)))

# 8.4 Trapezoidal rule
def curve(f, x0, x1, X, Y, ink=COPPER):
    return wire("M" + "L".join(f"{X(x0 + (x1 - x0) * i / 40):.1f} {Y(f(x0 + (x1 - x0) * i / 40)):.1f}" for i in range(41)), ink)
def quad(p, ink):
    fill, edge = INK[ink]
    return f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in p)}Z" fill="{fill}" stroke="{edge}"/>'
sq = lambda x: x * x
def under(n, X, Y, ink):
    h = 3 / n
    return "".join(quad([(X(i * h), Y(0)), (X(i * h), Y(sq(i * h))), (X((i + 1) * h), Y(sq((i + 1) * h))), (X((i + 1) * h), Y(0))], ink(i)) for i in range(n))
X1, Y1 = lambda x: 80 + 180 * x, lambda y: 206 - y
g = lambda x: 50 + 100 * x * x
X2, Y2 = lambda x: 30 + 93 * x, lambda y: 206 - 16.5 * y
save("l08-ch04-rule",
     panel("One piece of width h: the straight top joins f at the left end to f at the right end, and the curve lies a little below it", 250, "One trapezoid",
           quad([(80, 206), (80, Y1(g(0))), (260, Y1(g(1))), (260, 206)], "teal"), curve(g, 0, 1, X1, Y1), mid(80, 228, "x_i".replace("_i", '<tspan dy="4" font-size="11">i</tspan>')), mid(260, 228, 'x<tspan dy="4" font-size="11">i+1</tspan>'), mid(170, 228, "h", True),
           say(72, 186, "f(x", anchor="end", size=13).replace("f(x", 'f(x<tspan dy="3" font-size="11">i</tspan><tspan dy="-3">)</tspan>'), say(268, 130, 'f(x<tspan dy="3" font-size="11">i+1</tspan><tspan dy="-3">)</tspan>', size=13), say(16, 60, "copper: the curve", size=13)),
     panel("Six trapezoids of width one half under x squared from 0 to 3", 250, "Six trapezoids for x² on [0, 3]", under(6, X2, Y2, lambda i: "teal"), curve(sq, 0, 3, X2, Y2), *[mid(X2(i / 2), 228, f"{i / 2:g}", size=13) for i in range(7)]))
inks4 = ("teal", "blue", "grey", "copper")
save("l08-ch04-blocks",
     panel("Sixteen trapezoids in four blocks of four neighbours, one block for each rank", 250, "16 trapezoids, 4 ranks", under(16, X2, Y2, lambda i: inks4[i // 4]), *[mid(X2(.375 + .75 * k), 228, f"rank {k}", size=13) for k in range(4)]),
     panel("The four local integrals 0.140626, 0.984376, 2.671876 and 5.203126 are added into 9.0000043 on rank 0", 250, "One number per rank travels", heads, four(68, ("0.140626", "0.984376", "2.671876", "5.203126"), inks4, 13),
           *[wire(f"M{COL(k)} 104V128") for k in range(4)], wire(f"M{COL(3)} 128H{COL(0)}"), line(COL(0), 128, COL(0), 159), box(16, 160, 110, 38, "9.0000043", "teal", 14), say(138, 184, "on rank 0 only", size=13), say(100, 148, "MPI_Reduce, MPI_SUM", size=13)))

# 8.5 Reduce and Allreduce
def call(title, alt, gives, result):
    xs = (66, 170, 274)
    return panel(alt, 214, title, *[mid(x, 58, f"rank {k}", size=13) + box(x - 42, 68, 84, 36, gives[k], "copper" if k == 1 else "teal") + wire(f"M{x} 104V126") for k, x in enumerate(xs)],
                 wire("M274 126H66"), line(66, 126, 66, 155), box(24, 156, 84, 36, result, "blue"), say(120, 180, "on rank 0", size=13), say(100, 146, "MPI_SUM", size=13))
save("l08-ch05-puzzle",
     call("First call on every rank", "Rank 0 gives a = 1, rank 1 gives c = 2 and rank 2 gives a = 1, so b becomes 4 on rank 0", ("a = 1", "c = 2", "a = 1"), "b = 4"),
     call("Second call on every rank", "Rank 0 gives c = 2, rank 1 gives a = 1 and rank 2 gives c = 2, so d becomes 5 on rank 0", ("c = 2", "a = 1", "c = 2"), "d = 5"))
X8 = lambda k: 34 + 39 * k
def cells8(y, vals, ink):
    return "".join(box(X8(k) - 14, y, 28, 24, v, ink(k, v), 13) for k, v in enumerate(vals) if v != "")
v0 = [5, 2, -1, -3, 6, 5, -7, 2]
def treesum():
    rowsv = [v0, [7, "", -4, "", 11, "", -5, ""], [3, "", "", "", 6, "", "", ""], [9] + [""] * 7, [9, "", "", "", 9, "", "", ""], [9, "", 9, "", 9, "", 9, ""], [9] * 8]
    s = "".join(cells8(66 + 42 * i, r, lambda k, v: "blue" if i == 0 else "copper" if v == 9 else "teal") for i, r in enumerate(rowsv))
    for i, d in ((0, 1), (1, 2), (2, 4)):             # up: rank k+d sends to k
        y = 66 + 42 * i
        for k in range(0, 8, 2 * d): s += wire(f"M{X8(k)} {y + 24}V{y + 41}") + line(X8(k + d), y + 24, X8(k) + 10, y + 41)
    for i, d in ((3, 4), (4, 2), (5, 1)):             # down: rank k sends to k+d
        y = 66 + 42 * i
        for k in range(0, 8, 2 * d): s += wire(f"M{X8(k)} {y + 24}V{y + 41}") + line(X8(k) + 10, y + 24, X8(k + d) - (4 if d > 1 else 2), y + 41)
    return s
def fly():
    rowsv, s = [v0], ""
    for d in (1, 2, 4): rowsv.append([rowsv[-1][k] + rowsv[-1][k ^ d] for k in range(8)])
    s += "".join(cells8(66 + 84 * i, r, lambda k, v: "blue" if i == 0 else "copper" if v == 9 else "teal") for i, r in enumerate(rowsv))
    for i, d in enumerate((1, 2, 4)):
        y = 66 + 84 * i
        for k in range(8): s += line(X8(k), y + 24, X8(k), y + 82) + wire(f"M{X8(k)} {y + 24}L{X8(k ^ d)} {y + 82}")
    return s
ids = "".join(mid(X8(k), 58, k, size=12) for k in range(8))
save("l08-ch05-butterfly",
     panel("A tree adds the eight values into rank 0 in three steps, then sends the total 9 back to all ranks in three more steps", 362, "Reduce, then Bcast: 6 steps", ids, treesum()),
     panel("In the butterfly every rank exchanges its partial sum with a partner 1, then 2, then 4 ranks away, and all hold 9 after three steps", 362, "Butterfly: 3 steps", ids, fly()))

# 8.6 Scatter, gather and the others
n4, ones = ("1", "2", "3", "4"), ["teal"] * 4
def mini(y, inks="blue"):
    return "".join(box(COL(k) - 34 + 17 * j, y, 17, 34, j + 1, inks, 13) for k in range(4) for j in range(4))
joined = lambda y: "".join(box(16 + 77 * k, y, 77, 36, n4[k], "copper", 14) for k in range(4))
down = lambda y1, y2: "".join(line(COL(k), y1, COL(k), y2) for k in range(4))
def grid(x0, val, ink):
    return "".join(box(x0 + 32 * c, 78 + 29 * r, 32, 29, val(r, c), ink(r, c), 13) for r in range(4) for c in range(4)) + "".join(mid(x0 + 16 + 32 * c, 72, c, size=12) for c in range(4))
save("l08-ch06-moves",
     panel("Scatter from rank 1: its send buffer 1, 2, 3, 4 is cut up and rank k receives element k", 226, "MPI_Scatter, root 1", say(16, 56, "send buffer on rank 1", size=13), joined(66), down(102, 131), four(132, n4, ones), *[mid(COL(k), 188, f"rank {k}", size=13) for k in range(4)], mid(170, 212, "a different piece for each", size=13)),
     panel("Gather to rank 1: every rank sends one value and rank 1 receives 1, 2, 3, 4 in rank order", 226, "MPI_Gather, root 1", heads, four(66, n4, ones), down(102, 131), joined(132), mid(170, 188, "receive buffer on rank 1", size=13), mid(170, 212, "in rank order", size=13)),
     panel("Allgather: every rank sends one value and every rank receives 1, 2, 3, 4", 226, "MPI_Allgather, no root", heads, four(66, n4, ones), wire(f"M{COL(0)} 102V116M{COL(1)} 102V116M{COL(2)} 102V116M{COL(3)} 102V116M{COL(0)} 116H{COL(3)}"), down(116, 131), mini(132, "copper"), mid(170, 188, "receive buffer on every rank", size=13), mid(170, 212, "in rank order", size=13)),
     panel("Alltoall: before the call each rank is a column 1 to 4, 5 to 8, 9 to 12, 13 to 16. Afterwards rank 2 holds 3, 7, 11, 15", 226, "MPI_Alltoall, no root", mid(82, 56, "send, by rank", size=13), mid(258, 56, "receive, by rank", size=13), grid(18, lambda r, c: 4 * c + r + 1, lambda r, c: "copper" if r == 2 else "grey"), line(150, 136, 190, 136), grid(194, lambda r, c: 4 * r + c + 1, lambda r, c: "copper" if c == 2 else "grey"), mid(170, 214, "copper: what rank 2 receives", size=13)))
save("l08-ch06-scan",
     panel("Scan with sum: the ranks hold 1, 2, 3, 4 and receive 1, 3, 6, 10", 226, "MPI_Scan with MPI_SUM", heads, four(66, n4, ones), down(102, 131), four(132, ("1", "3", "6", "10"), ["copper"] * 4), *[mid(COL(k), 188, t, size=13) for k, t in enumerate(("1", "1+2", "1+2+3", "1+2+3+4"))], mid(170, 212, "each rank: the sum up to itself", size=13)),
     panel("Rank 1 scatters a matrix with four rows of four values: row k goes to rank k", 226, "Example 8: one row for each rank", say(16, 56, "matrix on rank 1", size=13), *[box(16 + 42 * c, 66 + 34 * r, 42, 32, 4 * r + c + 1, "copper" if r % 2 == 0 else "teal", 14) + (line(186, 82 + 34 * r, 236, 82 + 34 * r) if c == 0 else "") for r in range(4) for c in range(4)], *[box(240, 66 + 34 * r, 84, 32, f"rank {r}", "copper" if r % 2 == 0 else "teal", 14) for r in range(4)]))

# 8.7 Matrix-vector product
A = [[1, 2, 0, 1], [0, 1, 3, 0], [2, 0, 1, 1], [1, 1, 1, 1]]
xv = [1, 2, 3, 4]
yv = [sum(a * b for a, b in zip(r, xv)) for r in A]
def product(row):
    s = mid(80, 58, "A", True) + mid(212, 58, "x", True) + mid(296, 58, "y", True)
    s += "".join(box(16 + 32 * c, 68 + 32 * r, 32, 32, A[r][c], "copper" if r == row else "grey", 14) for r in range(4) for c in range(4))
    s += "".join(box(196, 68 + 32 * r, 32, 32, xv[r], "teal", 14) + box(278, 68 + 32 * r, 36, 32, yv[r] if r <= row else "", "copper" if r == row else "grey", 14) for r in range(4))
    return s + mid(170, 137, "×", True, 18) + mid(253, 137, "=", True, 18)
save("l08-ch07-product",
     panel("Row 0 of A, 1 2 0 1, times x, 1 2 3 4, gives y0 = 9", 238, "Entry 0 of y", product(0), mid(170, 222, "1·1 + 2·2 + 0·3 + 1·4 = 9")),
     panel("Row 1 of A, 0 1 3 0, times x, 1 2 3 4, gives y1 = 11", 238, "Entry 1 of y", product(1), mid(170, 222, "0·1 + 1·2 + 3·3 + 0·4 = 11")))
def own(title, alt, whole):
    s = mid(116, 60, "A: 8 rows", size=13) + mid(268, 60, "x", size=13)
    for r in range(8):
        s += say(16, 85 + 21 * r, r, size=12) + "".join(box(36 + 20 * c, 70 + 21 * r, 20, 21, "", "copper" if r in (4, 5) else "grey") for c in range(8))
        s += box(256, 70 + 21 * r, 24, 21, "", "teal" if whole or r in (4, 5) else "grey")
    return panel(alt, 256, title, s)
save("l08-ch07-owns",
     own("Rank 2 after the scatter", "With 8 rows and 4 ranks, rank 2 holds rows 4 and 5 of A and entries 4 and 5 of x", False),
     own("Rank 2 after MPI_Allgather", "Rank 2 still holds rows 4 and 5 of A, and now all 8 entries of x", True))

# 8.8 Sorting
def after(title, alt, lists, pivot):
    s = "".join(say(16, 75 + 42 * k, f"P{k}", True) + "".join(box(48 + 37 * j, 54 + 42 * k, 34, 32, v, "teal" if v <= pivot else "copper", 14) for j, v in enumerate(l)) for k, l in enumerate(lists))
    return panel(alt, 254, title, s, say(16, 240, f"teal: up to {pivot}, copper: above {pivot}", size=13))
save("l08-ch08-pivot",
     after("First value as pivot: 14", "With pivot 14 processes 0 to 3 hold 7, 7, 1 and 1 values", ([14, 3, 9, 1, 2, 10, 6], [7, 12, 5, 8, 4, 13, 11], [15], [16]), 14),
     after("Median of sorted P0 as pivot: 9", "With pivot 9 processes 0 to 3 hold 5, 4, 3 and 4 values", ([1, 2, 3, 6, 9], [4, 5, 7, 8], [10, 14, 15], [11, 12, 13, 16]), 9))
def phases(which):
    a, s = [3, 7, 4, 8, 6, 2, 1, 5], ""
    for i in range(8):
        old = a[:]
        for j in range(i % 2, 7, 2):
            if a[j] > a[j + 1]: a[j], a[j + 1] = a[j + 1], a[j]
        if i not in which: continue
        y = 50 + 44 * (i - which[0])
        s += say(16, y + 19, f"{i} {'odd' if i % 2 else 'even'}", size=13)
        for j in range(8):
            x = 78 + 28 * j + 7 * ((j + i % 2) // 2)
            alone = i % 2 and j in (0, 7)
            s += box(x, y, 28, 28, a[j], "grey" if alone else "copper" if a[j] != old[j] else "teal", 14)
    return s
save("l08-ch08-trace",
     panel("The list after phases 0 to 3: 37482615, 34728165, 34271856, 32417586", 246, "After phases 0 to 3", phases(range(4)), say(16, 234, "copper: this pair was swapped", size=13)),
     panel("The list after phases 4 to 7: 23145768, 21345678, 12345678, 12345678", 246, "After phases 4 to 7", phases(range(4, 8)), say(16, 234, "sorted after phase 6", size=13)))
def pairb(y, l, r, inkl, inkr):
    f = lambda x, vals, ink: "".join(box(x + 34 * j, y, 34, 32, v, ink(v), 14) for j, v in enumerate(vals))
    return f(16, l, inkl) + f(188, r, inkr)
lo, hi = [2, 5, 8, 9], [1, 4, 6, 7]
save("l08-ch08-split",
     panel("Rank 0 holds 2 5 8 9 and rank 1 holds 1 4 6 7. They exchange whole blocks", 186, "Exchange the blocks", mid(84, 58, "rank 0", size=13), mid(256, 58, "rank 1", size=13), pairb(68, lo, hi, lambda v: "teal", lambda v: "copper"), wire("M84 100L254 138", TEAL), tip(255, 138, 12, TEAL), wire("M256 100L86 138", COPPER), tip(85, 138, 168, COPPER), mid(84, 164, "gets 1 4 6 7", size=13), mid(256, 164, "gets 2 5 8 9", size=13)),
     panel("After merging, rank 0 keeps 1 2 4 5 and rank 1 keeps 6 7 8 9", 186, "Merge, keep one half", mid(84, 58, "rank 0", size=13), mid(256, 58, "rank 1", size=13), pairb(68, [1, 2, 4, 5], [6, 7, 8, 9], lambda v: "teal" if v in lo else "copper", lambda v: "teal" if v in lo else "copper"), mid(84, 130, "the 4 smallest", size=13), mid(256, 130, "the 4 largest", size=13), mid(170, 164, "colour: where the value came from", size=13)))

# 8.9 Recap
u = [0, 8, 4, 4, 12, 4, 8, 16]
w = [u[i] if i in (0, 7) else (u[i - 1] + u[i + 1]) / 2 for i in range(8)]
def halo(k):
    y, me = 66 + 42 * k, u[2 * k:2 * k + 2]
    ends = (u[2 * k - 1] if k else "", u[2 * k + 2] if k < 3 else "")
    return say(16, y + 21, f"rank {k}", size=13) + box(76, y, 52, 32, ends[0], "copper" if k else "grey") + "".join(box(136 + 54 * j, y, 52, 32, v, "teal") for j, v in enumerate(me)) + box(250, y, 52, 32, ends[1], "copper" if k < 3 else "grey")
change = [max(abs(w[i] - u[i]) for i in (2 * k, 2 * k + 1)) for k in range(4)]
save("l08-ch09-halo",
     panel("Each rank holds two values of its own and a copy of the nearest value of each neighbour. Ranks 0 and 3 have only one neighbour", 262, "After the two exchanges", mid(102, 58, "from left", size=12), mid(189, 58, "own", size=12), mid(276, 58, "from right", size=12), *[halo(k) for k in range(4)], say(16, 250, "grey: no neighbour (MPI_PROC_NULL)", size=13)),
     panel("New values 0 2, 6 8, 4 10, 10 16 and largest changes 6, 4, 8 and 2. The overall maximum is 8 on every rank", 262, "New values, largest change", mid(125, 58, "new", size=12), mid(232, 58, "change", size=12), *[say(16, 87 + 42 * k, f"rank {k}", size=13) + "".join(box(72 + 54 * j, 66 + 42 * k, 52, 32, f"{w[2 * k + j]:g}", "teal") for j in range(2)) + box(206, 66 + 42 * k, 52, 32, f"{change[k]:g}", "copper") for k in range(4)],
           wire("M264 66H276V224H264"), mid(303, 142, "max", size=13), mid(303, 162, f"{max(change):g}", True), say(16, 250, "MPI_Allreduce gives 8 to every rank", size=13)))
