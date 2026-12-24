"""Lecture 3 diagrams."""
from figures import *

GREY, COPPER, TEAL, BLUE = "#aaa69d", "#c98a52", "#3a9f86", "#5b8fd9"


def head(x, y, way, ink=GREY):                        # arrow head whose tip is at x, y
    a = {"up": (-5, 8, 5, 8), "left": (8, -5, 8, 5), "right": (-8, -5, -8, 5)}[way]
    return wire(f"M{x + a[0]} {y + a[1]}L{x} {y}L{x + a[2]} {y + a[3]}", ink)


col = lambda k: 20 + 77 * k                           # left edge of the k-th of four 69-wide boxes
mid = lambda k: col(k) + 34.5

# 3.1 Two worlds
save("l03-ch01-worlds",
     panel("Shared memory: thread 1 writes x into the one memory and thread 0 reads it", 240, "Shared: write, then read", box(24, 48, 128, 40, "Thread 1", "teal"), box(188, 48, 128, 40, "Thread 0", "teal"), box(24, 164, 292, 52, "One memory: x = 42", "blue"),
           wire("M88 88V163", COPPER), arrow(88, 163, COPPER), wire("M252 164V89", COPPER), head(252, 89, "up", COPPER), say(98, 130, "writes x"), say(242, 130, "reads x", anchor="end")),
     panel("Distributed memory: process 1 sends the value over the network and process 0 receives a copy", 240, "Distributed: send, receive", *[box(x, 48, 128, 34, f"Process {p}", "teal") + box(x, 88, 128, 34, "x = 42", "blue") for x, p in ((24, 1), (188, 0))],
           wire("M88 122V179", COPPER), arrow(88, 179, COPPER), wire("M252 180V123", COPPER), head(252, 123, "up", COPPER), say(98, 156, "sends"), say(242, 156, "receives", anchor="end"), box(24, 180, 292, 38, "Network", "copper")))

# 3.2 Shared and private variables
save("l03-ch02-variables",
     panel("Private: thread 0 has my_x equal to 5 and thread 1 has its own my_x equal to 9", 220, "Private: a copy for each thread", *[box(x, 52, 128, 40, f"Thread {k}", "teal") + wire(f"M{x + 64} 92V139") + box(x, 140, 128, 48, f"my_x = {v}", "copper") for x, k, v in ((24, 0, 5), (188, 1, 9))]),
     panel("Shared: both threads reach the same single variable limit", 220, "Shared: one copy for all", *[box(x, 52, 128, 40, f"Thread {k}", "teal") + wire(f"M{x + 64} 92V139") for x, k in ((24, 0), (188, 1))], box(24, 140, 292, 48, "limit = 10", "blue")))


def order(first):
    at = {first: 112, 1 - first: 222}
    lanes = "".join(say(16, 79 + 50 * k, f"Thread {k}") + wire(f"M90 {74 + 50 * k}H{at[k]}") + box(at[k], 56 + 50 * k, 96, 36, f"prints {(5, 9)[k]}", ("teal", "copper")[k]) for k in (0, 1))
    return panel(f"Thread {first} reaches its printf first, so its line comes out first", 206, f"Thread {first} gets there first", lanes, wire("M90 166H318"), head(318, 166, "right"), say(90, 190, "time"))
save("l03-ch02-orders", order(0), order(1))


# 3.3 Race condition; the same table is used for the lost count in 3.8
def trace(alt, title, last, rows, inks=("teal", "copper")):
    s = say(94, 58, "Thread 0", True, "middle") + say(200, 58, "Thread 1", True, "middle") + say(290, 58, last, True, "middle")
    for k, (a, b, value) in enumerate(rows):
        y = 70 + 40 * k
        s += say(18, y + 22, k + 1)
        for x, t, ink in ((44, a, inks[0]), (150, b, inks[1])):
            if t: s += box(x, y, 100, 32, t, "grey" if t == "waits" else ink, 14)
        s += box(262, y, 56, 32, value, "blue")
    return panel(alt, 242, title, s)
save("l03-ch03-trace",
     trace("Both threads read infinity before either writes, then thread 0 writes 5 and thread 1 writes 9, so min_x ends at 9", "No protection: ends at 9", "min_x", [("reads ∞", "", "∞"), ("", "reads ∞", "∞"), ("writes 5", "", "5"), ("", "writes 9", "9")]),
     trace("With a critical section thread 0 reads and writes while thread 1 waits, then thread 1 reads 5 and does not write", "Critical section: ends at 5", "min_x", [("reads ∞", "waits", "∞"), ("writes 5", "waits", "5"), ("", "reads 5", "5"), ("", "no write", "5")]))

# 3.4 Message passing
ranks = lambda values, ink: "".join(box(col(k), 50, 69, 38, f"Rank {k}", "teal", 14) + box(col(k), 94, 69, 38, f"n = {v}", ink(v), 14) for k, v in enumerate(values))
save("l03-ch04-bcast",
     panel("Before the broadcast rank 0 has n equal to 100 and the other ranks have 0", 160, "Before MPI_Bcast", ranks((100, 0, 0, 0), lambda v: "copper" if v else "grey")),
     panel("After the broadcast all four ranks have n equal to 100", 160, "After MPI_Bcast", ranks((100,) * 4, lambda v: "copper")))
parts = (325, 950, 1575, 2200)


def gather(alt, title, steps):
    s = "".join(say(mid(k), 58, f"Rank {k}", True, "middle", 14) + box(col(k), 68, 69, 32, v, "blue", 14) for k, v in enumerate(parts))
    for r, moves in enumerate(steps):
        y = 134 + 60 * r
        s += say(20, y - 8, f"Step {r + 1}", size=13)
        for src, dst, value, result in moves:
            s += box(col(dst), y, 69, 32, result, "teal", 14) + box(col(src), y, 69, 32, value, "copper", 14)
            if src - dst > 1: s += wire(f"M{col(src)} {y + 16}H{col(dst) + 70}", COPPER)
            s += head(col(dst) + 70, y + 16, "left", COPPER) if src - dst > 1 else ""
    return panel(alt, 310, title, s)
save("l03-ch04-reduce",
     gather("Rank 0 receives 950, 1575 and 2200 one after another in three steps", "By hand: three steps", [[(1, 0, 950, 1275)], [(2, 0, 1575, 2850)], [(3, 0, 2200, 5050)]]),
     gather("In a tree, ranks 1 and 3 send at the same time, then rank 2 sends its subtotal, so two steps are enough", "Tree: two steps", [[(1, 0, 950, 1275), (3, 2, 2200, 3775)], [(2, 0, 3775, 5050)]]))

# 3.5 The four steps
inks = ("teal", "copper", "blue", "grey")
plain = lambda *a: box(*a).replace('fill="#26282c"', 'fill="none"').replace('stroke="#5a5d63"', 'stroke="#aaa69d"')     # belongs to no process
grid = lambda draw: "".join(draw(90 + 20 * i, 50 + 20 * j, 18, 18, j) for j in range(8) for i in range(8))
save("l03-ch05-steps",
     panel("Decomposition: the eight by eight grid becomes 64 tasks, one for each point", 236, "1. Decomposition: 64 tasks", grid(lambda x, y, w, h, j: plain(x, y, w, h))),
     panel("Assignment: each of four processes gets two rows, 16 points", 236, "2. Assignment: 16 points each", grid(lambda x, y, w, h, j: box(x, y, w, h, "", inks[j // 2])), *[say(74, 74 + 40 * k, f"p{k}", True, "end") + say(262, 74 + 40 * k, "2 rows") for k in range(4)]),
     panel("Orchestration: each process adds its own points, then the four sums are combined into one", 236, "3. Orchestration: combine", *[box(col(k), 50, 69, 36, f"p{k}", inks[k]) + wire(f"M{mid(k)} 86V103") + box(col(k), 104, 69, 36, "own sum", inks[k], 13) + wire(f"M{mid(k)} 140V179") + arrow(mid(k), 179) for k in range(4)], plain(20, 180, 300, 36, "one sum")),
     panel("Mapping: four processes are placed on four processors", 236, "4. Mapping: onto processors", *[box(col(k), 60, 69, 40, f"p{k}", inks[k]) + wire(f"M{mid(k)} 100V155") + arrow(mid(k), 155) + plain(col(k), 156, 69, 40, f"P{k}") for k in range(4)]))


# 3.6 Mapping: eight processes on four processors
def lanes(alt, title, slices):
    w = 264 / slices
    s = "".join(say(16, 74 + 38 * k, f"P{k}", True) + "".join(box(52 + w * t, 54 + 38 * k, w - 2, 30, f"p{k + 4 * (t * 2 // slices if slices == 2 else t % 2)}", ("copper", "teal")[t % 2], 13) for t in range(slices)) for k in range(4))
    return panel(alt, 238, title, s, wire("M52 210H318"), head(318, 210, "right"), say(52, 229, "time", size=14))
save("l03-ch06-sharing",
     lanes("Space sharing: processes 0 to 3 run to the end, then processes 4 to 7 start", "Space sharing", 2),
     lanes("Time sharing: each processor alternates between two processes in short slices", "Time sharing", 8))


# 3.7 Grid sum: n = 4, p = 4, one unit of time is 13.5 px, one operation is 24 px high
def profile(alt, title, blocks):
    X, Y = 40, 160
    s = "".join(say(30, Y - 24 * k + 17, k, anchor="end", size=13) for k in range(1, 5))
    t = 0
    for length, high, text, ink in blocks:
        s += box(X + 13.5 * t, Y - 24 * high, 13.5 * length - 1, 24 * high, text, ink, 12); t += length
    s += wire(f"M{X} {Y + 4}H322") + "".join(wire(f"M{X + 13.5 * v} {Y + 4}v6") + say(X + 13.5 * v, Y + 25, v, anchor="middle", size=13) for v in (0, 4, 8, 12, 16, 20))
    return panel(alt, 214, title, say(16, 52, "operations at once", size=13), s, say(X, 205, "time", size=13))
save("l03-ch07-profile",
     profile("One shared sum: four units of time with four operations at once, then sixteen units with one at a time", "One shared sum: 20 units", [(4, 4, "phase 1", "teal"), (16, 1, "16 adds, one at a time", "copper")]),
     profile("Local sums: four units for phase 1, four units for the local sums, then four units with one addition at a time", "Local sums: 12 units", [(4, 4, "phase 1", "teal"), (4, 4, "local", "blue"), (4, 1, "4 adds", "copper")]))

# 3.8 Histogram
local = [(2, 2, 1, 0, 0), (2, 1, 0, 1, 1), (0, 0, 1, 2, 2), (2, 0, 0, 0, 3)]
total = [sum(r[b] for r in local) for b in range(5)]
assert total == [6, 3, 2, 3, 6]
row = lambda y, name, values, ink: say(16, y + 20, name) + "".join(box(94 + 46 * b, y, 42, 28, v, ink, 14) for b, v in enumerate(values))
save("l03-ch08-local",
     trace("Both threads read a count of 2 and both write 3, so one count is lost", "Shared count: one is lost", "count", [("reads 2", "", "2"), ("", "reads 2", "2"), ("writes 3", "", "3"), ("", "writes 3", "3")]),
     panel("Each thread has its own row of five counts; adding each column gives 6, 3, 2, 3, 6", 242, "Local counts, then add", *[say(115 + 46 * b, 56, b, True, "middle") for b in range(5)], say(16, 56, "Bin"), *[row(66 + 32 * k, f"Thread {k}", r, "teal") for k, r in enumerate(local)], wire("M94 200H320"), row(207, "Total", total, "copper")))


def cache(alt, title, step):
    s = ""
    for line in range(2):
        y = 66 + 70 * line
        s += say(16, y - 8, f"Cache line {line}", size=14)
        for c in range(16):
            at = 16 * line + c
            owner = at // step if at % step < 5 and at // step < 4 else None
            s += box(18 + 19 * c, y, 18, 30, "" if owner is None else owner, "grey" if owner is None else ("teal", "copper", "blue", "teal")[owner], 12)
    return panel(alt, 186, title, s)
save("l03-ch08-lines",
     cache("Packed: counts of threads 0, 1, 2 and the first count of thread 3 share one cache line", "Packed: 5 counts a row", 5),
     cache("Spaced: threads 0 and 1 share one cache line, threads 2 and 3 share the other", "Spaced: 8 counts a row", 8))

# 3.9 The pattern behind both examples
save("l03-ch09-pattern",
     panel("Four threads all update one shared variable, one at a time", 250, "Every update is shared", *[box(col(k), 50, 69, 40, f"T{k}", "teal") + wire(f"M{mid(k)} 90V179", COPPER) + arrow(mid(k), 179, COPPER) for k in range(4)], box(20, 180, 300, 46, "shared: n updates in turn", "copper")),
     panel("Four threads each update a private variable, then the four results are combined", 250, "Work privately, combine once", *[box(col(k), 50, 69, 40, f"T{k}", "teal") + wire(f"M{mid(k)} 90V103") + box(col(k), 104, 69, 40, "private", "blue", 14) + wire(f"M{mid(k)} 144V179", COPPER) + arrow(mid(k), 179, COPPER) for k in range(4)], box(20, 180, 300, 46, "shared: p updates in turn", "copper")))
