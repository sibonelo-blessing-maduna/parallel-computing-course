"""Lecture 5 diagrams."""
import math
from figures import *

TEAL, COPPER, BLUE, GREY = "#3a9f86", "#c98a52", "#5b8fd9", "#5a5d63"
mid = lambda x, y, text, name=False, size=15: say(x, y, text, name, "middle", size)


def link(x1, y1, x2, y2, ink="#aaa69d"):               # a straight arrow in any direction, tip at x2, y2
    a = math.atan2(y2 - y1, x2 - x1)
    head = "".join(f"M{x2 - 9 * math.cos(a + s):.1f} {y2 - 9 * math.sin(a + s):.1f}L{x2:g} {y2:g}" for s in (.5, -.5))
    return wire(f"M{x1:g} {y1:g}L{x2:g} {y2:g}{head}", ink)


# 5.1 omp for
def rows(own, cell=27, x0=52):                         # one row per thread, ten iterations; own(thread, i) says who runs i
    return "".join(say(16, 72 + 38 * t, f"T{t}", True) + "".join(box(x0 + cell * i, 52 + 38 * t, cell - 3, 30, i, "teal", 13) if own(t, i) else box(x0 + cell * i, 52 + 38 * t, cell - 3, 30) for i in range(10)) for t in range(4))
def blocks(sizes):
    who = [t for t, n in enumerate(sizes) for _ in range(n)]
    return lambda t, i: who[i] == t
save("l05-ch01-split",
     panel("A parallel region alone: each of the four threads runs all ten iterations", 236, "Parallel region alone", rows(lambda t, i: True), say(16, 222, "40 iterations run, 10 needed")),
     panel("With omp for: thread 0 runs iterations 0 to 2, thread 1 runs 3 to 5, thread 2 runs 6 and 7, thread 3 runs 8 and 9", 236, "With omp for", rows(blocks((3, 3, 2, 2))), say(16, 222, "10 iterations run, each one once")))

# 5.2 Schedules: the real maps of schedmap_run1.txt and schedmap_run2.txt
RUN1 = {"static": "000000111111222222333333", "static,1": "012301230123012301230123", "static,4": "000011112222333300001111",
        "dynamic": "123123213132312312312312", "guided": "111111222223333333221132"}
RUN2 = {"dynamic": "312312312312132132132132"}
def schedule(title, who, alt, note):
    s, w = "", 11.6
    for t in range(4):
        y = 48 + 30 * t
        s += say(16, y + 17, f"T{t}", True, size=14) + "".join(box(round(44 + w * i, 1), y, 10, 24, "", "teal" if who[i] == str(t) else "grey") for i in range(24))
    s += "".join(mid(round(49 + w * i, 1), 186, i, size=12) for i in (0, 4, 8, 12, 16, 20, 23))
    return panel(alt, 224, title, s, say(16, 210, note, size=13))
save("l05-ch02-static",
     schedule("static", RUN1["static"], "Static: one block of six iterations for each thread", "one block of 6 per thread"),
     schedule("static,1", RUN1["static,1"], "Static with chunk 1: iterations dealt out in turn", "single iterations, dealt in turn"),
     schedule("static,4", RUN1["static,4"], "Static with chunk 4: threads 0 and 1 get two blocks, threads 2 and 3 get one", "blocks of 4, dealt in turn"),
     schedule("guided", RUN1["guided"], "Guided: the first block has six iterations and later blocks shrink to one; thread 0 gets none", "first 6, then 5, then smaller and smaller"))
save("l05-ch02-dynamic",
     schedule("dynamic, first run", RUN1["dynamic"], "Dynamic, first run: iterations 0 to 23 went to threads 1, 2 and 3 in an irregular order", "thread 0 got nothing"),
     schedule("dynamic, second run", RUN2["dynamic"], "Dynamic, second run: a different irregular order, again without thread 0", "same program, different map"))

# 5.3 Ordered: eight iterations, work of 4 units, ordered block of 1 unit
def lanes(title, alt, owner):
    free, turn, bars = [0] * 4, 0, [[] for _ in range(4)]
    for i in range(8):
        t = owner(i)
        done = free[t] + 4
        start = max(done, turn)
        bars[t] += [("teal", free[t], done, i)] + ([("grey", done, start, "")] if start > done else []) + [("copper", start, start + 1, "")]
        free[t] = turn = start + 1
    u, s = 10, ""
    for t in range(4):
        y = 52 + 38 * t
        s += say(16, y + 20, f"T{t}", True) + "".join(box(44 + u * a, y, u * (b - a), 30, n, ink, 13) for ink, a, b, n in bars[t])
    end = 44 + u * turn
    return panel(alt, 246, title, s, wire(f"M{end} 46V206", COPPER), mid(end if end < 300 else 300, 224, f"{turn} units"))
save("l05-ch03-lanes",
     lanes("static: threads take turns", "With the static schedule each thread waits for the whole block of the thread before it, and the loop takes 28 units", lambda i: i // 2),
     lanes("static,1: work overlaps", "With chunk 1 the four threads work at the same time and the loop takes 13 units", lambda i: i % 4))

# 5.4 Loop-carried dependencies
def fib(title, alt, first_wrong, note):
    s = ""
    for t in range(4):
        y = 50 + 40 * t
        s += say(16, y + 21, f"T{t}", True) + "".join(box(46 + 40 * k, y, 36, 32, 2 + 7 * t + k, "copper" if 2 + 7 * t + k >= first_wrong else "teal", 14) for k in range(7))
    return panel(alt, 244, title, s, say(16, 230, note))
save("l05-ch04-fib",
     fib("One run: 21 entries wrong", "Thread 0 computes entries 2 to 8 correctly and entries 9 to 29 of threads 1, 2 and 3 are wrong", 9, "wrong from entry 9 onwards"),
     fib("Another run: 7 entries wrong", "Entries 2 to 22 are right and entries 23 to 29 of thread 3 are wrong", 23, "wrong from entry 23 onwards"))
def two(*arrows):
    left, right = ("B[0] = tmp", "A[1] = B[1]", "tmp = A[0]"), ("B[1] = tmp", "A[2] = B[2]", "tmp = A[1]")
    y = [76, 126, 176]
    used = {(0, a) for a, b, c in arrows} | {(1, b) for a, b, c in arrows}
    s = mid(75, 62, "iteration 0", size=13) + mid(265, 62, "iteration 1", size=13)
    s += "".join(box(16 + 190 * c, y[r], 118, 36, text, "blue" if (c, r) in used else "grey", 14) for c, col in enumerate((left, right)) for r, text in enumerate(col))
    return s + "".join(link(136, y[a] + 18 + d, 204, y[b] + 18 + e, ink) for (a, b, ink), (d, e) in zip(arrows, ((0, 0), (0, 0))))
save("l05-ch04-unroll",
     panel("Two flow dependencies: iteration 0 writes tmp and iteration 1 reads it; iteration 0 writes A[1] and iteration 1 reads it", 250, "Flow: write, then read", two((2, 0, TEAL), (1, 2, TEAL)), say(16, 236, "tmp and A[1] carry values forward", size=14)),
     panel("One anti dependency: iteration 0 reads B[1] and iteration 1 writes it later", 250, "Anti: read, then write", two((1, 0, COPPER)), say(16, 236, "B[1] must be read before it changes", size=14)))

# 5.5 Reduction
DATA = (3, 1, 4, 1, 5, 9, 2, 6)
def reduce(title, alt, start, f, outer, final):
    s, total = "", None
    for t in range(4):
        x = 20 + 78.7 * t
        part = f(DATA[2 * t], DATA[2 * t + 1])
        s += box(x, 46, 30, 32, DATA[2 * t], "blue") + box(x + 34, 46, 30, 32, DATA[2 * t + 1], "blue") + wire(f"M{x + 32} 80V98") + arrow(x + 32, 98)
        s += box(x, 100, 64, 34, start, "grey", 12 if len(start) > 3 else 14) + wire(f"M{x + 32} 134V152") + arrow(x + 32, 152) + box(x, 154, 64, 34, part, "teal")
        s += wire(f"M{x + 32} 188V206")
    return panel(alt, 292, title, s, wire("M52 206H288M170 206V222"), arrow(170, 222), box(96, 224, 148, 34, final, "copper"), mid(170, 280, outer, size=13))
save("l05-ch05-copies",
     reduce("reduction(+:s)", "Four local copies start at 0, collect 4, 5, 14 and 8, and are added to the original s, giving 31", "0", lambda a, b: a + b, "s was 0 before the loop", "s = 31"),
     reduce("reduction(max:m)", "Four local copies start at the smallest int, collect 3, 4, 9 and 6, and combine to 9", "INT_MIN", max, "m was 3 before the loop", "m = 9"))

# 5.6 Collapse
def grid(who, label):
    inks = ("teal", "copper", "blue", "grey")
    s = "".join(mid(96 + 50 * j, 62, f"j={j}", size=13) for j in range(5))
    for k in range(2):
        s += say(16, 95 + 46 * k, f"k={k}", size=14)
        s += "".join(box(74 + 50 * j, 72 + 46 * k, 44, 38, f"T{who(k, j)}", inks[who(k, j)], 14) for j in range(5))
    return s + "".join(say(16, 186 + 20 * n, line, size=14) for n, line in enumerate(label))
save("l05-ch06-grid",
     panel("omp for on the k loop: thread 0 runs all of k = 0, thread 1 runs all of k = 1, threads 2 and 3 run nothing", 224, "Only the k loop is shared", grid(lambda k, j: k, ("2 iterations to hand out", "T2 and T3 have no work"))),
     panel("One flat loop in chunks of two: thread 0 has t = 0, 1, 8, 9, thread 1 has 2, 3, thread 2 has 4, 5, thread 3 has 6, 7", 224, "One loop of 10, static,2", grid(lambda k, j: (5 * k + j) // 2 % 4, ("10 iterations to hand out", "all four threads have work"))))

# 5.7 lastprivate and nowait
def after(title, alt, value, last):
    s = "".join(box(20 + 78.7 * t, 50, 64, 32, f"T{t}", "grey", 14) + wire(f"M{52 + 78.7 * t:.1f} 82V98") + box(20 + 78.7 * t, 98, 64, 36, f"a = {t + 2}", "teal" if last and t == 3 else "copper", 14) for t in range(4))
    if last: s += wire("M288.1 134V156H170V176", TEAL) + arrow(170, 176, TEAL)
    return panel(alt, 246, title, s, box(110, 178, 120, 38, f"a = {value}", "teal" if last else "grey"), mid(170, 236, "after the loop", size=13))
save("l05-ch07-last",
     after("private(a)", "The four private copies are thrown away and the outer a is still -1", "-1", False),
     after("lastprivate(a)", "Thread 3 ran the last iteration, so its value 5 is copied to the outer a", "5", True))
def wait(title, alt, owner, note):
    s = say(16, 66, "Loop 2 writes", size=13) + say(16, 208, "Loop 3 reads", size=13)
    for k in range(8):
        x, a, b = 18 + 38.5 * k, k // 2, owner(k)
        good = a == b
        s += box(x, 76, 35, 40, "", "teal" if a % 2 == 0 else "blue") + mid(x + 17.5, 93, f"z{k}", True, 13) + mid(x + 17.5, 110, f"T{a}", size=12)
        s += link(x + 17.5, 118, x + 17.5, 146, TEAL if good else COPPER)
        s += box(x, 148, 35, 40, "", "teal" if b % 2 == 0 else "blue") + mid(x + 17.5, 165, f"y{k + 1}", True, 13) + mid(x + 17.5, 182, f"T{b}", size=12)
    return panel(alt, 246, title, s, say(16, 232, note, size=14))
save("l05-ch07-nowait",
     wait("Both loops static", "Each thread reads only the z values it wrote itself", lambda k: k // 2, "0 of 8 reads need another thread"),
     wait("Loop 3 with static,1", "Six of the eight reads need a z value that another thread writes", lambda k: k % 4, "6 of 8 reads need another thread"))

# 5.8 single and master
def lane4(title, alt, single):
    s, runner = "", 2 if single else 0
    for t in range(4):
        y = 52 + 38 * t
        s += say(16, y + 20, f"T{t}", True)
        if t == runner: s += box(46, y, 150, 30, "the block", "copper", 14) + box(202, y, 118, 30, "next work", "teal", 14)
        elif single: s += box(46, y, 150, 30, "wait", "grey", 14) + box(202, y, 118, 30, "next work", "teal", 14)
        else: s += box(46, y, 118, 30, "next work", "teal", 14)
    if single: s += wire("M199 46V206", COPPER) + mid(199, 224, "implied barrier", size=13)
    else: s += say(46, 224, "no barrier: T1 to T3 go straight on", size=13)
    return panel(alt, 240, title, s)
save("l05-ch08-lanes",
     lane4("single: one thread, then all", "Single: thread 2 runs the block while the other threads wait, then all four go on", True),
     lane4("master: thread 0 only", "Master: thread 0 runs the block while threads 1, 2 and 3 skip it and go on at once", False))
def rates(title, alt, copied):
    s = ""
    for t in range(4):
        x = 20 + 78.7 * t
        s += box(x, 50, 64, 32, f"T{t}", "grey", 14) + box(x, 100, 64, 36, "0.001251" if t == 0 else "not set", "copper" if t == 0 else "grey", 12) + wire(f"M{x + 32:.1f} 82V100")
        s += box(x, 188, 64, 36, "0.001251" if copied or t == 0 else "?", "copper" if t == 0 else "teal" if copied else "grey", 12)
        if copied and t: s += wire(f"M{x + 32:.1f} 162V186", TEAL) + arrow(x + 32, 186, TEAL)
    s += wire("M52 136V188", COPPER) + (wire("M52 162H288.1", TEAL) if copied else "")
    return panel(alt, 250, title, s, mid(170, 242, "rate after the single", size=13))
save("l05-ch08-copy",
     rates("Without copyprivate", "Only thread 0, which ran the block, has the value; the other three private copies were never set", False),
     rates("With copyprivate(rate)", "The value of thread 0 is copied to the private rate of every other thread", True))

# 5.9 The worked problem
X = (2, 4, 4, 4, 5, 5, 7, 9)
def variance(title, alt, f, middle, label):
    s = ""
    for t in range(4):
        x = 20 + 78.7 * t
        s += "".join(box(x + 34 * k, 46, 30, 32, f(X[2 * t + k]), "blue") for k in (0, 1)) + wire(f"M{x + 32:.1f} 78V98") + arrow(x + 32, 98)
        s += box(x, 100, 64, 34, f(X[2 * t]) + f(X[2 * t + 1]), "teal") + mid(x + 32, 152, f"T{t}", size=13) + wire(f"M{x + 32:.1f} 160V174")
    return panel(alt, 262, title, s, wire("M52 174H288.1M170 174V190"), arrow(170, 190), box(80, 192, 180, 36, middle, "copper"), mid(170, 248, label, size=13))
save("l05-ch09-variance",
     variance("Loop 1: add the values", "Thread sums 6, 8, 10 and 16 combine to 40, and one thread sets the mean to 5", lambda v: v, "sum = 40", "one thread: mean = 40 / 8 = 5"),
     variance("Loop 2: add the squares", "Thread sums 10, 2, 0 and 20 combine to 32, so the variance is 4", lambda v: (v - 5) ** 2, "sq = 32", "variance = 32 / 8 = 4"))
