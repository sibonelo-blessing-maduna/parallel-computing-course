"""Lecture 10 diagrams."""
import math, random
from figures import *

TEAL, COPPER, BLUE = "#3a9f86", "#c98a52", "#5b8fd9"
mid = lambda x, y, t, size=13, name=False: say(x, y, t, name, "middle", size)
X4 = lambda k: 51.5 + 79 * k
def line(x1, y1, x2, y2, ink="#aaa69d"):              # a line with an arrow head at its end
    a = math.atan2(y2 - y1, x2 - x1)
    p = [(x2 - 9 * math.cos(a + s), y2 - 9 * math.sin(a + s)) for s in (.55, -.55)]
    return wire(f"M{x1:g} {y1:g}L{x2:g} {y2:g}M{p[0][0]:.1f} {p[0][1]:.1f}L{x2:g} {y2:g}L{p[1][0]:.1f} {p[1][1]:.1f}", ink)
def ring(x, y, w, h, ink=TEAL):                       # the outline of a communicator
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="none" stroke="{ink}" stroke-width="2" stroke-dasharray="6 4"/>'
def four(y, texts, inks, size=15, h=34, w=70):
    return "".join(box(X4(k) - w / 2, y, w, h, texts[k], inks[k], size) for k in range(4))
heads = "".join(mid(X4(k), 58, f"rank {k}") for k in range(4))
def two(x, y, w, h, first, second, ink, size=15):     # a box with two lines of text
    return box(x, y, w, h, "", ink) + mid(x + w / 2, y + h / 2 - 3, first, size, True) + mid(x + w / 2, y + h / 2 + 14, second, 12)

# 10.1 Why communicators
save("l10-ch01-skip",
     panel("Four ranks put 0, 1, 2 and 3 into MPI_Allreduce and all four receive 6", 250, "All four ranks call", heads, four(66, "0123", ["teal"] * 4), *[line(X4(k), 100, X4(k), 137) for k in range(4)], box(16, 138, 306, 34, "MPI_Allreduce, sum", "blue"), *[line(X4(k), 172, X4(k), 197) for k in range(4)], four(198, "6666", ["copper"] * 4)),
     panel("Ranks 0, 1 and 2 call MPI_Allreduce, rank 3 goes past it to MPI_Finalize, and no rank has a sum", 250, "Rank 3 skips the call", heads, four(66, "0123", ["teal"] * 3 + ["grey"]), *[line(X4(k), 100, X4(k), 137) for k in range(3)], box(16, 138, 228, 34, "needs the number of rank 3", "blue"), line(X4(3), 100, X4(3), 197), four(198, ["no sum"] * 3 + ["Finalize"], ["grey"] * 4, 13)))
def team(x, w, title, context, was, ink, edge):
    n = len(was); step = w / n
    return ring(x, 48, w, 166, edge) + mid(x + w / 2, 70, title, 14, True) + "".join(mid(x + step * (k + .5), 98, f"world {r}", 12) + box(x + step * (k + .5) - 20, 106, 40, 36, k, ink) for k, r in enumerate(was)) + mid(x + w / 2, 168, "group: " + ", ".join(map(str, was))) + mid(x + w / 2, 194, context)
save("l10-ch01-parts",
     panel("MPI_COMM_WORLD: a group with processes 0 to 3 and its own context", 230, "One communicator for all", team(16, 308, "MPI_COMM_WORLD", "context: conversation 1", (0, 1, 2, 3), "teal", TEAL)),
     panel("Two smaller communicators: world ranks 0 and 1 in one, 2 and 3 in the other, each numbered 0 and 1", 230, "Two smaller ones", team(16, 148, "first pair", "conversation 2", (0, 1), "copper", COPPER), team(176, 148, "second pair", "conversation 3", (2, 3), "blue", BLUE)))

# 10.2 Contexts and dup
def lanes(top, bottom, inks):
    return "".join(two(16 + 162 * k, 48, 146, 46, *top[k], inks[k]) + line(89 + 162 * k, 94, 89 + 162 * k, 189) + two(16 + 162 * k, 190, 146, 46, *bottom[k], inks[k]) for k in range(2))
gap = lambda x, w, y=126: f'<rect x="{x}" y="{y}" width="{w}" height="32" rx="6" fill="#26282c" stroke="#5a5d63"/>'
save("l10-ch02-match",
     panel("One communicator: the first receive, the library's, gets value 1, and the second receive, yours, gets value 2", 252, "One communicator: swapped", lanes((("your value: 1", "sent first"), ("library value: 2", "sent second")), (("library gets 1", "receives first"), ("you get 2", "receive second")), ("copper", "copper")), gap(16, 308), mid(170, 147, "MPI_COMM_WORLD, tag 0", 14, True)),
     panel("Two communicators: value 1 travels in MPI_COMM_WORLD to your receive, and value 2 travels in libcomm to the library's receive", 252, "Two communicators: correct", lanes((("your value: 1", "sent first"), ("library value: 2", "sent second")), (("you get 1", "receive second"), ("library gets 2", "receives first")), ("teal", "blue")), gap(16, 146), gap(178, 146), mid(89, 147, "world, tag 0", 14, True), mid(251, 147, "libcomm, tag 0", 14, True)))
def cross(texts, inks, edge):
    s = mid(81, 58, "rank 0") + mid(259, 58, "rank 1")
    for (x, y), t, i in zip(((16, 70), (16, 150), (194, 70), (194, 150)), texts, inks):
        s += two(x, y, 130, 46, *t, i, 14)
    return s + line(146, 93, 193, 173, edge) + line(146, 173, 193, 93, edge)
save("l10-ch02-buffer",
     panel("Buffered: the first send of rank 0 returns, so the second send happens, and both receives of rank 1 find their message", 214, "First send is buffered", cross((("Send, world", "returns at once"), ("Send, libcomm", "goes out"), ("Recv, libcomm", "completes"), ("Recv, world", "completes")), ["teal"] * 4, TEAL)),
     panel("Not buffered: the first send of rank 0 waits for the second receive of rank 1, which waits for the second send of rank 0", 214, "First send is not buffered", cross((("Send, world", "waits"), ("Send, libcomm", "never reached"), ("Recv, libcomm", "waits"), ("Recv, world", "never reached")), ("copper", "grey", "copper", "grey"), COPPER)))

# 10.3 Groups
A, B = [3, 1, 0, 2], [4, 2, 5, 3]
def incl(name, g, ink, colour):
    X6, G = lambda k: 44 + 50.4 * k, lambda k: 69 + 67 * k
    return panel(f"Group {name}: " + ", ".join(f"world rank {w} becomes rank {k}" for k, w in enumerate(g)), 252, f"{name} = {{{', '.join(map(str, g))}}}", say(16, 54, "world rank", size=13), *[box(X6(k) - 19, 62, 38, 32, k, ink if k in g else "grey") for k in range(6)], *[line(X6(w), 94, G(k), 167, colour) for k, w in enumerate(g)], *[box(G(k) - 23, 168, 46, 34, w, ink) + mid(G(k), 222, f"rank {k}") for k, w in enumerate(g)], mid(170, 241, "rank in the new group", 13))
save("l10-ch03-incl", incl("A", A, "teal", TEAL), incl("B", B, "blue", BLUE))
def sets(title, alt, ua, ub):
    def r(y, name, vals, ink):
        return say(16, y + 21, name, True) + "".join(box(82 + 40 * k, y, 35, 32, v, ink(v)) for k, v in enumerate(vals))
    return panel(alt, 184, title, r(44, "A", A, lambda v: "teal" if v in ua else "grey"), r(82, "B", B, lambda v: "blue" if v in ub else "grey"), wire("M16 126H324", "#5a5d63"), r(138, "result", [v for v in A if v in ua] + [v for v in B if v in ub], lambda v: "teal" if v in ua else "blue"))
save("l10-ch03-sets",
     sets("Union of A and B", "Union: 3, 1, 0, 2 from A, then 4, 5 from B", A, [4, 5]), sets("Intersection of A and B", "Intersection: 3, 2 in the order of A", [3, 2], []),
     sets("Difference: A without B", "Difference A without B: 1, 0", [1, 0], []), sets("Difference: B without A", "Difference B without A: 4, 5", [], [4, 5]))
def excl(out):
    left = [k for k in range(4) if k != out]
    return panel(f"Excluding rank {out}: " + ", ".join(f"world rank {w} becomes {k}" for k, w in enumerate(left)), 196, f"Exclude world rank {out}", say(16, 54, "world rank", size=13), four(62, "0123", ["copper" if k == out else "teal" for k in range(4)]), *[line(X4(k), 96, X4(k), 133) for k in left], four(134, [str(left.index(k)) if k in left else "none" for k in range(4)], ["grey" if k == out else "teal" for k in range(4)]), say(16, 186, "rank in the new group", size=13))
save("l10-ch03-excl", excl(3), excl(1))

# 10.4 MPI_Comm_create
H = lambda k: (22 if k < 4 else 182) + 35 * (k % 4)
cells = lambda y, t, ink: "".join(box(H(k), y, 31, 32, t(k), ink(k), 14) for k in range(8))
half = lambda k: "teal" if k < 4 else "blue"
save("l10-ch04-two",
     panel("Ranks 0 to 3 build the group 0, 1, 2, 3 and ranks 4 to 7 build the group 4, 5, 6, 7", 246, "Each process builds one group", ring(14, 46, 312, 66, "#aaa69d"), cells(54, lambda k: k, half), mid(170, 104, "MPI_COMM_WORLD"), line(90, 112, 90, 151, TEAL), line(250, 112, 250, 151, BLUE), box(16, 152, 148, 38, "0, 1, 2, 3", "teal"), box(176, 152, 148, 38, "4, 5, 6, 7", "blue"), mid(90, 212, "group of ranks 0 to 3"), mid(250, 212, "group of ranks 4 to 7"), mid(170, 234, "a group is only a list")),
     panel("MPI_Comm_create returns two communicators with new ranks 0 to 3 each; the sums of the world ranks are 6 and 22", 246, "Two communicators, two sums", ring(16, 46, 148, 126, TEAL), ring(176, 46, 148, 126, BLUE), *[mid(a, 66, "world rank") + mid(a, 124, "new rank") for a in (90, 250)], cells(72, lambda k: k, lambda k: "grey"), cells(130, lambda k: k % 4, half), box(52, 192, 76, 32, "sum 6", "teal"), box(212, 192, 76, 32, "sum 22", "blue")))
save("l10-ch04-null",
     panel("All four ranks call MPI_Comm_create. Ranks 0, 1 and 2 get a communicator and rank 3 gets MPI_COMM_NULL", 236, "Group 0, 1, 2 on 4 processes", heads, four(66, "0123", ["teal"] * 3 + ["copper"]), *[line(X4(k), 100, X4(k), 123) + line(X4(k), 158, X4(k), 181) for k in range(4)], box(16, 124, 306, 34, "MPI_Comm_create", "blue"), four(182, ["new 0", "new 1", "new 2", "NULL"], ["teal"] * 3 + ["copper"], 14)),
     panel("With 6 processes, ranks 4 and 5 use the list 4, 5, 6, 7, but there is no rank 6 or 7", 236, "Example 2 with 6 processes", say(16, 54, "world rank", size=13), *[box(X4(0) - 35 + 52 * k, 66, 46, 34, k, "grey" if k < 4 else "teal") for k in range(6)], line(247, 100, 133, 153), line(299, 100, 185, 153), *[box(110 + 52 * k, 154, 46, 34, 4 + k, "teal" if k < 2 else "copper") for k in range(4)], say(16, 176, "ranks2"), mid(263, 208, "no such ranks")))

# 10.5 MPI_Comm_split
save("l10-ch05-small",
     panel("Ranks 0 and 2 pass color 5, ranks 1 and 3 pass color 7, and all pass key 0", 176, "Each process passes two numbers", heads, *[two(X4(k) - 35, 72, 70, 56, "color " + "57"[k % 2], "key 0", "teal" if k % 2 == 0 else "blue", 14) for k in range(4)], mid(170, 156, "one collective call")),
     panel("Two teams: world ranks 0 and 2 become ranks 0 and 1, and world ranks 1 and 3 become ranks 0 and 1", 176, "Each colour becomes a communicator", *[ring(16 + 160 * c, 46, 148, 114, (TEAL, BLUE)[c]) + mid(90 + 160 * c, 68, f"colour {5 + 2 * c}", 14, True) + "".join(mid(54 + 160 * c + 72 * j, 94, f"world {c + 2 * j}", 12) + box(29 + 160 * c + 72 * j, 104, 50, 38, j, ("teal", "blue")[c]) for j in range(2)) for c in range(2)]))
color, key = "U31132331 2U2".replace(" ", ""), [0, 1, 2, 3, 1, 9, 3, 8, 1, 0, 0, 0]
hue = {"U": "grey", "3": "teal", "1": "copper", "2": "blue"}
def sort(c):
    t = sorted((k for k in range(12) if color[k] == c), key=lambda k: (key[k], k))
    r = lambda y, name, f: say(16, y + 21, name, size=14) + "".join(mid(113 + 58 * j, y + 21, f(k, j), 14, name == "key") for j, k in enumerate(t))
    return panel(f"Color {c}: " + ", ".join(f"{'abcdefghijkl'[k]} with key {key[k]} becomes rank {j}" for j, k in enumerate(t)), 206, f"Colour {c}, sorted by key", say(16, 73, "process", size=14), *[box(90 + 58 * j, 50, 46, 36, "abcdefghijkl"[k], hue[c]) for j, k in enumerate(t)], r(88, "key", lambda k, j: key[k]), r(114, "old rank", lambda k, j: k), say(16, 175, "new rank", size=14), *[box(90 + 58 * j, 152, 46, 36, j, hue[c]) for j in range(len(t))])
save("l10-ch05-twelve",
     panel("Twelve processes a to l with their color and key", 206, "Twelve processes: colour, key", *[two(16 + 79 * (k % 4), 44 + 52 * (k // 4), 71, 46, "abcdefghijkl"[k], f"{color[k]}, {key[k]}", hue[color[k]], 14) for k in range(12)]),
     sort("3"), sort("1"), sort("2"))

# 10.6 Rows and columns
def grid(R, C, ink, w, step, extra=""):
    return "".join(mid(60 + step * c + w / 2, 58, f"col {c}") for c in range(C)) + "".join(say(16, 90 + 44 * r, f"row {r}", size=13) for r in range(R)) + "".join(box(60 + step * c, 68 + 44 * r, w, 34, r + R * c, ink(r, c)) for r in range(R) for c in range(C)) + extra
hues = ("teal", "copper", "blue", "grey")
save("l10-ch06-grid",
     panel("Color is the row: the rows are 0 3 6 9, 1 4 7 10 and 2 5 8 11", 206, "Split 1: color = row", grid(3, 4, lambda r, c: hues[r], 60, 67)),
     panel("Color is the column: the columns are 0 1 2, 3 4 5, 6 7 8 and 9 10 11", 206, "Split 2: color = column", grid(3, 4, lambda r, c: hues[c], 60, 67)))
save("l10-ch06-max",
     panel("Rows of the 2 by 4 grid: 0 2 4 6 with maximum 6, and 1 3 5 7 with maximum 7", 186, "Row maximum", grid(2, 4, lambda r, c: hues[r], 46, 52, "".join(say(274, 90 + 44 * r, f"max {6 + r}", True, size=14) for r in range(2)))),
     panel("Columns of the 2 by 4 grid have the maxima 1, 3, 5 and 7", 186, "Column maximum", grid(2, 4, lambda r, c: hues[c], 46, 52, say(16, 172, "max", size=13) + "".join(mid(83 + 52 * c, 172, 2 * c + 1, 14, True) for c in range(4)))))
def square(second, inks):
    at = ((24, 54), (24, 164), (206, 54), (206, 164))
    return "".join(two(x, y, 110, 50, f"rank {k}", second[k], inks[k], 14) for k, (x, y) in enumerate(at))
both = lambda x1, y1, x2, y2, ink: line(x1, y1, x2, y2, ink) + line(x2, y2, x1, y1, ink)
save("l10-ch06-order",
     panel("All ranks do the row first: 0 with 2 and 1 with 3. Then the column: 0 with 1 and 2 with 3", 236, "Same order: works", square(["row, column"] * 4, ["teal"] * 4), both(135, 79, 205, 79, TEAL), both(135, 189, 205, 189, TEAL), both(79, 105, 79, 163, BLUE), both(261, 105, 261, 163, BLUE), mid(170, 70, "1st"), mid(170, 208, "1st"), say(88, 139, "2nd", size=13), say(252, 139, "2nd", anchor="end", size=13)),
     panel("Mixed order: rank 0 waits for 2, 2 waits for 3, 3 waits for 1 and 1 waits for 0", 236, "Mixed order: a circle of waiting", square(["row first", "column first", "column first", "row first"], ["copper"] * 4), line(135, 79, 205, 79, COPPER), line(261, 105, 261, 163, COPPER), line(205, 189, 135, 189, COPPER), line(79, 163, 79, 105, COPPER), mid(170, 139, "waits for")))

# 10.7 Monte Carlo pi
def sample():                                         # random points that do not touch each other or a border; keep a set with 78 hits
    for seed in range(1000):
        g, p = random.Random(seed), []
        while len(p) < 100:
            x, y = g.uniform(-.96, .96), g.uniform(-.96, .96)
            if abs(math.hypot(x, y) - 1) > .035 and all(math.dist((x, y), q) > .06 for q in p): p.append((x, y))
        if sum(x * x + y * y < 1 for x, y in p) == 78: return p
dots = "".join(f'<circle cx="{170 + 108 * x:.1f}" cy="{154 + 108 * y:.1f}" r="3" fill="{TEAL if x * x + y * y < 1 else COPPER}"/>' for x, y in sample())
save("l10-ch07-darts",
     panel("One hundred random points in a square of side 2: 78 are inside the circle of radius 1 and 22 are outside", 276, "100 random points", f'<rect x="62" y="46" width="216" height="216" fill="none" stroke="#aaa69d" stroke-width="2"/><circle cx="170" cy="154" r="108" fill="none" stroke="{BLUE}" stroke-width="2"/>', dots),
     panel("78 of 100 points inside gives the share 0.78, and four times that is 3.12", 276, "From points to pi", box(50, 50, 240, 44, "78 inside, 22 outside", "teal"), line(170, 94, 170, 127), box(50, 128, 240, 44, "share inside: 78/100 = 0.78", "blue"), line(170, 172, 170, 205), box(50, 206, 240, 44, "estimate: 4 × 0.78 = 3.12", "copper")))
W3 = lambda k: 70 + 100 * k
save("l10-ch07-roles",
     panel("In MPI_COMM_WORLD the workers 0, 1 and 2 send requests to the server, rank 3, and it sends points back", 240, "MPI_COMM_WORLD: requests, points", *[box(W3(k) - 42, 48, 84, 38, f"worker {k}", "teal", 14) + line(W3(k) - 9, 86, W3(k) - 9, 163, COPPER) + line(W3(k) + 9, 164, W3(k) + 9, 87, BLUE) for k in range(3)], box(28, 164, 284, 38, "server: rank 3", "copper"), say(40, 226, "down: request", size=13), say(300, 226, "up: 1,000 points", anchor="end", size=13)),
     panel("In the workers communicator only ranks 0, 1 and 2 call MPI_Allreduce. The server holds MPI_COMM_NULL", 240, "workers: adding the counts", ring(16, 42, 308, 116, TEAL), *[box(W3(k) - 42, 52, 84, 38, f"worker {k}", "teal", 14) + both(W3(k), 91, W3(k), 111, TEAL) for k in range(3)], box(28, 112, 284, 36, "MPI_Allreduce, sum", "blue"), box(28, 176, 284, 38, "server: MPI_COMM_NULL", "grey")))

# 10.8 Recap
def make(title, alt, groups, nulls):                 # groups: lists of world ranks in the order of their new ranks
    s, x = say(16, 52, "old communicator", size=13) + four(60, "0123", ["grey"] * 4), 16
    for g, ink, edge in groups:
        w, n = 76 * len(g) + (2 if len(g) == 4 else -3), len(g)
        s += ring(x, 112, w, 84, edge) + "".join(mid(x + w * (k + .5) / n, 134, f"was {r}", 12) + box(x + w * (k + .5) / n - 26, 144, 52, 38, k, ink) for k, r in enumerate(g)); x += w + 8
    for r in nulls:
        s += mid(x + 36, 134, f"was {r}", 12) + box(x + 6, 144, 62, 38, "NULL", "grey", 14); x += 77
    return panel(alt, 208, title, s)
save("l10-ch08-ways",
     make("MPI_Comm_dup", "Duplicate: ranks 0 to 3 stay the same in a new communicator", [([0, 1, 2, 3], "teal", TEAL)], []),
     make("MPI_Comm_create, group 0, 1, 2", "Create with the group 0, 1, 2: rank 3 gets MPI_COMM_NULL", [([0, 1, 2], "teal", TEAL)], [3]),
     make("MPI_Comm_split, color = rank % 2", "Split by parity: 0 and 2 in one communicator, 1 and 3 in the other", [([0, 2], "teal", TEAL), ([1, 3], "blue", BLUE)], []),
     make("MPI_Comm_split, key = -rank", "Split with rank 0 left out and key minus rank: old ranks 3, 2, 1 become 0, 1, 2", [([3, 2, 1], "teal", TEAL)], [0]))
def block(x, y, name, rows, ink):
    return box(x, y, 100, 66, "", ink) + mid(x + 50, y + 17, name, 12) + "".join(mid(x + 36 + 28 * j, y + 37 + 19 * i, rows[i][2 * j], 15, True) for i in (0, 1) for j in (0, 1))
save("l10-ch08-matvec",
     panel("Step 1: x parts 1, 2 and 3, 4 are broadcast down the two columns of the process grid. Each process holds a 2 by 2 block of A", 274, "Broadcast x down each column", *[box(x, 44, 100, 32, t, "copper") + line(x + 50, 76, x + 50, 99, COPPER) + line(x + 50, 166, x + 50, 189, COPPER) for x, t in ((50, "x: 1, 2"), (190, "x: 3, 4"))], block(50, 100, "rank 0", ("1 2", "0 1"), "teal"), block(50, 190, "rank 1", ("2 0", "1 1"), "blue"), block(190, 100, "rank 2", ("0 1", "3 1"), "teal"), block(190, 190, "rank 3", ("1 1", "0 2"), "blue")),
     panel("Step 2: the partial results 5, 2 and 4, 13 add to 9, 15 in row 0, and 2, 3 and 7, 8 add to 9, 11 in row 1", 274, "Add the parts along each row", *[box(16, y, 76, 56, "", i) + mid(54, y + 20, f"rank {r}", 12) + mid(54, y + 43, a, 15, True) + mid(105, y + 35, "+", 16) + box(118, y, 76, 56, "", i) + mid(156, y + 20, f"rank {r + 2}", 12) + mid(156, y + 43, b, 15, True) + line(194, y + 28, 239, y + 28) + box(240, y, 84, 56, "", "copper") + mid(282, y + 20, f"on rank {r}", 12) + mid(282, y + 43, c, 15, True) for r, y, i, a, b, c in ((0, 80, "teal", "5, 2", "4, 13", "9, 15"), (1, 170, "blue", "2, 3", "7, 8", "9, 11"))], mid(170, 254, "y = 9, 15, 9, 11")))
