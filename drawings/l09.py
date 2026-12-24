"""Lecture 9 diagrams. Every block, displacement and extent is computed from the numbers in the chapter's program."""
from figures import *

TEAL, COPPER, BLUE = "#3a9f86", "#c98a52", "#5b8fd9"
L, W = 16, 308                                        # left edge and width of the drawing area


def mid(x, y, text, name=False, size=13):
    return say(x, y, text, name, "middle", size)


def strip(y, n, ink, text=lambda i: "", h=30, size=12, x=L, w=None):          # n cells of memory in a row
    w = w or W / n
    return "".join(box(x + w * i, y, w, h, text(i), ink(i), size) for i in range(n))


def brace(x1, x2, y, label, ink="#aaa69d", size=13):   # measures from x1 to x2, below a strip
    return wire(f"M{x1:g} {y}v7H{x2:g}v-7", ink) + mid((x1 + x2) / 2, y + 23, label, size=size)


def grid(x, y, rows, cols, ink, text=lambda i: i + 1, w=38, h=30, size=14):   # a matrix stored row by row
    return "".join(box(x + w * (i % cols), y + h * (i // cols), w, h, text(i), ink(i), size) for i in range(rows * cols))


def owner(starts, lens):                               # which block does index i belong to?
    return lambda i: next((k for k, (s, n) in enumerate(zip(starts, lens)) if s <= i < s + n), None)


def shade(own, inks=("teal", "blue")):
    return lambda i: "grey" if own(i) is None else inks[own(i) % len(inks)]


down = lambda x, y1, y2, ink="#aaa69d": wire(f"M{x:g} {y1:g}V{y2 - 1:g}", ink) + arrow(x, y2, ink)

# 9.1 Scatterv
N, counts = 4, [4, 3, 2, 1]
slide, upper = [N * r for r in range(4)], [r * (N + 1) for r in range(4)]


def cuts(displs, title, alt):
    own, w = owner(displs, counts), W / 16
    return panel(alt, 156, title, *[mid(L + w * (d + n / 2), 58, f"r{r}", True) for r, (d, n) in enumerate(zip(displs, counts))],
                 strip(68, 16, shade(own), lambda i: i + 1), *[wire(f"M{L + w * d + w / 2:g} 101v10") + mid(L + w * d + w / 2, 126, d) for d in displs], say(L, 144, "displacement of each piece", size=12))


def tri(displs, title, alt):
    own = owner(displs, counts)
    return panel(alt, 176, title, *[say(28, 66 + 30 * r, f"rank {r}", size=13) for r in range(4)], grid(94, 46, 4, 4, shade(own)))


save("l09-ch01-cuts",
     cuts(slide, "displs = 0, 4, 8, 12", "Sixteen integers in a row. Rank 0 gets 1 to 4, rank 1 gets 5 to 7, rank 2 gets 9 and 10, rank 3 gets 13"),
     cuts(upper, "displs = 0, 5, 10, 15", "Sixteen integers in a row. Rank 0 gets 1 to 4, rank 1 gets 6 to 8, rank 2 gets 11 and 12, rank 3 gets 16"))
save("l09-ch01-triangles",
     tri(slide, "displs = 0, 4, 8, 12", "The pieces start in column 0 of each row and form an upper-left triangle"),
     tri(upper, "displs = 0, 5, 10, 15", "The pieces start on the main diagonal and form the upper triangle"))

# 9.2 Gatherv
own = owner(upper, counts)
save("l09-ch02-triangle",
     panel("Rank 0 holds 1 to 4, rank 1 holds 6 to 8, rank 2 holds 11 and 12, rank 3 holds 16", 182, "What each rank holds", *[say(28, 66 + 32 * r, f"rank {r}", size=13) + strip(46 + 32 * r, counts[r], lambda i: ("teal", "blue")[r % 2], lambda i: upper[r] + i + 1, 28, 14, 94, 38) for r in range(4)]),
     panel("The root's matrix: the four pieces lie on and above the diagonal and every other cell is still 0", 182, "The root's matrix afterwards", grid(94, 48, 4, 4, shade(own), lambda i: 0 if own(i) is None else i + 1)))
cnt = [3, 3, 2, 2]
dis = [sum(cnt[:r]) for r in range(4)]
own = owner(dis, cnt)
val = lambda i: 100 * own(i) + i - dis[own(i)]
save("l09-ch02-block",
     panel("Ten slots at the root. The four pieces have 3, 3, 2 and 2 elements and start at 0, 3, 6 and 8", 190, "Gatherv: only the root has it", strip(76, 10, shade(own), val),
           *[mid(L + 30.8 * (d + n / 2), 62, f"rank {r}", True, 12) + wire(f"M{L + 30.8 * d + 15.4:g} 109v10") + mid(L + 30.8 * d + 15.4, 134, d) for r, (d, n) in enumerate(zip(dis, cnt))], say(L, 160, "displacement = sum of the earlier counts", size=13)),
     panel("Four ranks, and each one has the same ten values", 190, "Allgatherv: everyone has it", *[say(L, 65 + 34 * r, f"r{r}", True, size=13) + strip(46 + 34 * r, 10, shade(own), val, 28, 12, 44, 28) for r in range(4)]))

# 9.3 Alltoallv
S = [[2, 3, 2], [3, 3, 1], [1, 2, 4]]
SD = [[0, 2, 5], [0, 3, 6], [0, 1, 3]]
R = [[S[i][j] for i in range(3)] for j in range(3)]
RD = [[0, 2, 5], [0, 3, 6], [0, 2, 3]]
INK3 = ("teal", "copper", "blue")
assert all(SD[r] == [sum(S[r][:j]) for j in range(3)] and RD[r] == [sum(R[r][:j]) for j in range(3)] for r in range(3))
recv = [["."] * 9 for _ in range(3)]
for j in range(3):
    for i in range(3):
        for k in range(R[j][i]):
            recv[j][RD[j][i] + k] = chr(65 + 7 * i + SD[i][j] + k)
assert ["".join(r) for r in recv] == ["ABHIJO...", "CDEKLMPQ.", "FGNRSTU.."]


def sends():
    s = ""
    for r in range(3):
        y = 46 + 58 * r
        s += say(L, y + 19, f"rank {r}", size=13)
        for j in range(3):
            x = 72 + 33 * SD[r][j] + 10 * j
            s += "".join(box(x + 33 * k, y, 33, 28, chr(65 + 7 * r + SD[r][j] + k), INK3[r], 14) for k in range(S[r][j])) + mid(x + 16.5 * S[r][j], y + 43, f"to {j}")
    return s


def receives():
    s = ""
    for r in range(3):
        y, own = 46 + 58 * r, owner(RD[r], R[r])
        s += say(L, y + 19, f"rank {r}", size=13) + strip(y, 9, lambda i: "grey" if own(i) is None else INK3[own(i)], lambda i: recv[r][i], 28, 14, 72, 28)
        s += "".join(mid(72 + 28 * (RD[r][i] + R[r][i] / 2), y + 43, f"{i}") for i in range(3))
    return s


save("l09-ch03-letters",
     panel("Send buffers. Rank 0 cuts AB, CDE, FG. Rank 1 cuts HIJ, KLM, N. Rank 2 cuts O, PQ, RSTU. The pieces go to ranks 0, 1 and 2", 224, "Send buffers, cut in pieces", sends()),
     panel("Receive buffers. Rank 0 has ABHIJO and three dots, rank 1 has CDEKLMPQ and one dot, rank 2 has FGNRSTU and two dots", 224, "Receive buffers, with senders", receives()))


def table(T, title, alt, row, col, lit):
    s = mid(203, 56, f"{col} 0, 1, 2") + "".join(say(L, 88 + 38 * r, f"{row} {r}", size=13) for r in range(3))
    return panel(alt, 194, title, s, *[box(116 + 58 * c, 66 + 38 * r, 58, 38, T[r][c], "copper" if lit(r, c) else "grey") for r in range(3) for c in range(3)])


save("l09-ch03-tables",
     table(S, "sendcounts, one row per sender", "Send table with rows 2 3 2, 3 3 1 and 1 2 4. Row 1 is marked", "sender", "to rank", lambda r, c: r == 1),
     table(R, "recvcounts, one row per receiver", "Receive table with rows 2 3 1, 3 3 2 and 2 1 4. Column 1 is marked and holds 3, 3, 1", "receiver", "from rank", lambda r, c: c == 1))

# 9.4 Typemap, size and extent: (double, 0), (char, 8)
pair = lambda b: "teal" if b % 16 < 8 else "copper" if b % 16 == 8 else "grey"
w, v = W / 16, W / 32
save("l09-ch04-bytes",
     panel("Sixteen bytes. The double fills bytes 0 to 7, the char is byte 8, and bytes 9 to 15 are padding", 190, "One element, byte by byte", mid(L + 4 * w, 58, "double", True), mid(L + 8.5 * w, 58, "char", True), mid(L + 12.6 * w, 58, "padding"), strip(68, 16, pair, lambda i: i), brace(L, L + 9 * w, 104, "9 bytes of data: the size"), brace(L, L + 16 * w, 142, "16 bytes: the extent")),
     panel("Two elements in a row. The first starts at byte 0 and the second at byte 16. Its char is byte 24", 190, "Two elements in a row", mid(L + 8 * v, 58, "element 0", True), mid(L + 24 * v, 58, "element 1", True), strip(68, 32, pair), *[wire(f"M{L + v * (b + .5):g} 101v10") + mid(L + v * (b + .5), 126, b) for b in (0, 8, 16, 24)], brace(L, L + 16 * v, 142, "one extent")))

# 9.5 Contiguous
row2 = lambda i: "teal" if i // 4 == 2 else "grey"
save("l09-ch05-row",
     panel("A four by four matrix with row 2, the values 9 to 12, marked", 182, "Row 2 of the matrix", *[say(28, 66 + 30 * r, f"row {r}", size=13) for r in range(4)], grid(94, 46, 4, 4, row2)),
     panel("The same sixteen values in one line of memory. Row 2 fills indices 8 to 11 without gaps", 182, "The same matrix in memory", strip(82, 16, row2, lambda i: i + 1), wire(f"M{L + w * 8.5:g} 81V68"), mid(L + w * 8.5, 61, "&amp;a[2][0]", True, 12), brace(L + 8 * w, L + 12 * w, 118, "1 rowtype = 4 floats"), say(L, 166, "one row after another", size=13)))
step = lambda y, text, ink, note="": box(L, y, 150, 34, text, ink, 13) + say(178, y + 22, note, size=13)
save("l09-ch05-self",
     panel("As printed: rank 0 calls MPI_Send to itself and waits for a receive that comes later in the same program", 172, "Rank 0, as printed", step(48, "MPI_Send to 0", "copper", "may wait here"), down(91, 82, 106), step(106, "MPI_Recv from 0", "grey", "not reached"), say(L, 158, "The send waits for the line below it.", size=13)),
     panel("Repaired: rank 0 posts MPI_Irecv, then sends to itself and the others, then waits", 172, "Rank 0, repaired", box(L, 46, 150, 28, "MPI_Irecv from 0", "teal", 13), say(178, 65, "returns at once", size=13), down(91, 74, 90), box(L, 90, 150, 28, "MPI_Send to 0 to 3", "copper", 13), say(178, 109, "finds the receive", size=13), down(91, 118, 134), box(L, 134, 150, 28, "MPI_Wait", "teal", 13), say(178, 153, "b is now filled", size=13)))

# 9.6 Vector
col1 = lambda i: "teal" if i % 4 == 1 else "grey"
save("l09-ch06-column",
     panel("A four by four matrix with column 1, the values 2, 6, 10 and 14, marked", 196, "Column 1 of the matrix", mid(94 + 38 * 1.5, 56, "column 1"), *[say(28, 84 + 30 * r, f"row {r}", size=13) for r in range(4)], grid(94, 64, 4, 4, col1)),
     panel("The column in memory: indices 1, 5, 9 and 13. The stride is 4 and the gap is 3", 196, "The same column in memory", *[mid(L + w * (i + .5), 58, i) for i in (1, 5, 9, 13)], strip(68, 16, col1, lambda i: i + 1), brace(L + 2 * w, L + 5 * w, 104, "gap 3", size=12), brace(L + 5 * w, L + 9 * w, 142, "stride 4: start to start", size=12)))


def walk(start, title, alt, foot):
    c, take = W / 20, [start + 4 * k for k in range(4)]
    ink = lambda i: "grey" if i not in take else "teal" if i < 16 else "copper"
    return panel(alt, 160, title, strip(68, 16, ink, lambda i: i + 1 if i in take else "", w=c), *[box(L + c * i, 68, c, 30, "?", "copper", 12) for i in take if i > 15],
                 *[mid(L + c * (i + .5), 58, i, size=12) for i in take], wire(f"M{L + 16 * c:g} 100V118"), say(L + 16 * c - 6, 118, "the array ends here", anchor="end", size=13), say(L, 144, foot, size=13))


save("l09-ch06-address",
     walk(4, "Start at &amp;a[1][0]", "Starting at index 4 the type takes indices 4, 8, 12 and 16. Index 16 is outside the array", "takes 5, 9, 13 and one value that is not ours"),
     walk(1, "Start at &amp;a[0][1]", "Starting at index 1 the type takes indices 1, 5, 9 and 13, all inside the array", "takes 2, 6, 10, 14: column 1"))


def two(step4, title, alt, foot):
    a, b = [4 * k for k in range(4)], [step4 + 4 * k for k in range(4)]
    return panel(alt, 262, title, grid(94, 44, 8, 4, lambda i: "teal" if i in a else "blue" if i in b else "grey", h=22, size=13), say(L, 240, foot, size=13))


save("l09-ch06-extent",
     two(13, "Extent 52 bytes = 13 floats", "An eight by four matrix. The first element takes 1, 5, 9, 13 and the second takes 14, 18, 22, 26", "The second element starts at index 13."),
     two(1, "Extent 4 bytes = 1 float", "An eight by four matrix. The first element takes 1, 5, 9, 13 and the second takes 2, 6, 10, 14", "The second element starts at index 1."))

# 9.7 Indexed
len2, dis2 = [4, 2], [5, 12]
len5, dis5 = [4, 2, 2, 6, 6], [0, 8, 12, 16, 23]
c = W / 29
save("l09-ch07-blocks",
     panel("Sixteen floats. A block of 4 starts at index 5 and a block of 2 starts at index 12", 164, "Lengths 4, 2 at 5, 12", strip(68, 16, shade(owner(dis2, len2)), lambda i: i + 1), *[mid(L + w * (d + .5), 58, d) for d in dis2], *[brace(L + w * d, L + w * (d + n), 104, n) for d, n in zip(dis2, len2)], say(L, 148, "above: start index. below: length", size=13)),
     panel("Twenty-nine doubles. Blocks of 4, 2, 2, 6 and 6 start at 0, 8, 12, 16 and 23", 164, "Lengths 4, 2, 2, 6, 6", strip(68, 29, shade(owner(dis5, len5))), *[mid(L + c * (d + .5), 58, d) for d in dis5], *[brace(L + c * d, L + c * (d + n), 104, n) for d, n in zip(dis5, len5)], say(L, 148, "20 of 29 doubles are taken", size=13)))
own = owner(upper, counts)
flat = [i + 1 for i in range(16) if own(i) is not None]
save("l09-ch07-shapes",
     panel("Received with the triangle type: the ten values lie on and above the diagonal and the rest is 0", 182, "Receive 1 triangle", grid(94, 46, 4, 4, shade(own), lambda i: 0 if own(i) is None else i + 1)),
     panel("Received as ten integers: 1 2 3 4 6 7 8 11 12 16 lie side by side", 182, "Receive 10 MPI_INT", strip(76, 10, lambda i: shade(own)(flat[i] - 1), lambda i: flat[i], size=14), mid(170, 62, "flat"), say(L, 134, "the same ten values, side by side", size=13)))

# 9.8 Struct: three ints and a double
b = W / 24
fields = [("x", 0, 4, "teal"), ("y", 4, 4, "teal"), ("z", 8, 4, "teal"), ("pad", 12, 4, "grey"), ("mass", 16, 8, "copper")]
part = "".join(box(L + b * d, 68, b * n, 34, t, i, 14) for t, d, n, i in fields)
save("l09-ch08-bytes",
     panel("Twenty-four bytes: x at 0, y at 4, z at 8, padding from 12 to 15, mass at 16", 182, "A particle in memory", *[say(L + b * d, 58, d, size=13) for _, d, _, _ in fields], part, brace(L, L + 24 * b, 108, "20 bytes of data, extent 24"), say(L, 156, "above: byte where the field starts", size=13)),
     panel("Addresses 1000, 1004, 1008 and 1016 minus 1000 give displacements 0, 4, 8 and 16", 182, "From address to displacement", say(84, 58, "address", size=13), say(224, 58, "displacement", size=13), *[say(L, 82 + 26 * k, t, True, size=13) + box(84, 64 + 26 * k, 66, 24, 1000 + d, "grey", 13) + mid(188, 82 + 26 * k, "- 1000") + box(224, 64 + 26 * k, 60, 24, d, i, 13) for k, (t, d, _, i) in enumerate(f for f in fields if f[0] != "pad")]))


def trace(order, title, alt):
    d, s = [1000, 1004, 1008, 1016], "".join(mid(128 + 56 * k, 54, f"[{k}]") for k in range(4))
    for n, i in enumerate([None] + order):
        if i is not None: d[i] -= d[0]
        s += say(L, 80 + 30 * n, "start" if i is None else f"i = {i}", size=13) + "".join(box(101 + 56 * k, 62 + 30 * n, 54, 26, d[k], "grey" if k != i else "teal" if order[0] == 3 else "copper", 13) for k in range(4))
    return panel(alt, 226, title, s), list(d)


a1, d1 = trace([3, 2, 1, 0], "Counting down: 3, 2, 1, 0", "Counting down ends with 0, 4, 8, 16")
a2, d2 = trace([0, 1, 2, 3], "Counting up: 0, 1, 2, 3", "Counting up ends with 0, 1004, 1008, 1016")
assert d1 == [0, 4, 8, 16] and d2 == [0, 1004, 1008, 1016]
save("l09-ch08-loop", a1, a2)

# 9.9 Recap
own7 = owner(dis2, len2)
small = [("double", 0, 8, "teal"), ("char", 8, 1, "copper"), ("", 9, 7, "grey")]
one = lambda title, alt, ink, foot: panel(alt, 122, title, strip(48, 16, ink, lambda i: i), say(L, 104, foot, size=13))
save("l09-ch09-types",
     one("Contiguous", "Four neighbouring elements, indices 0 to 3", lambda i: "teal" if i < 4 else "grey", "count 4"),
     one("Vector", "Single elements at indices 0, 4, 8 and 12", lambda i: "teal" if i % 4 == 0 else "grey", "count 4, blocklength 1, stride 4"),
     one("Indexed", "Blocks of 4, 3, 2 and 1 elements at indices 0, 5, 10 and 15", lambda i: "teal" if owner(upper, counts)(i) is not None else "grey", "lengths 4, 3, 2, 1 at 0, 5, 10, 15"),
     panel("Struct: x, y and z at bytes 0, 4 and 8, four bytes of padding, and mass at byte 16", 122, "Struct", part.replace('y="68"', 'y="48"').replace(f'y="{68 + 17 + 14 * .36:g}"', f'y="{48 + 17 + 14 * .36:g}"'), say(L, 104, "types int, int, int, double; bytes 0, 4, 8, 16", size=13)))
cc, cd = [3, 2, 1], [0, 3, 5]
who = lambda i: owner(cd, cc)(i % 6)
save("l09-ch09-columns",
     panel("A four by six matrix. Rank 0 gets columns 0 to 2, rank 1 columns 3 and 4, rank 2 column 5", 206, "On the root: 4 rows, 6 columns", *[mid(26 + 48 * (d + n / 2), 60, f"rank {r}", True) for r, (d, n) in enumerate(zip(cd, cc))], grid(26, 70, 4, 6, lambda i: INK3[who(i)], w=48)),
     panel("Rank 0 holds a four by three matrix, rank 1 a four by two matrix and rank 2 a four by one matrix", 206, "What each rank receives", *[mid(x + 21 * n, 60, f"rank {r}", True) + grid(x, 70, 4, n, lambda i: INK3[r], lambda i: 6 * (i // n) + d + i % n + 1, 42) for r, (x, d, n) in enumerate(zip((20, 164, 266), cd, cc))]))
