"""Lecture 4 diagrams."""
from figures import *

TEAL, COPPER, BLUE, GREY = "#3a9f86", "#c98a52", "#5b8fd9", "#5a5d63"
mid = lambda x, y, text, name=False, size=15: say(x, y, text, name, "middle", size)
dash = lambda d, ink=GREY: f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="2" stroke-dasharray="4 4"/>'

# 4.1 What is OpenMP?
save("l04-ch01-parts",
     panel("The three parts of OpenMP: directives read by the compiler, library routines called by the program, environment variables read when the program starts", 262, "The three parts",
           *[box(16, y, 308, 58, "", ink) + say(28, y + 24, name, True) + say(28, y + 45, text, size=13) for y, ink, name, text in
             ((46, "teal", "Directives", "#pragma omp parallel"), (114, "copper", "Library routines", "omp_get_thread_num()"), (182, "blue", "Environment variables", "OMP_NUM_THREADS=2"))]),
     panel("One process holds shared memory and four threads, and each thread has its own stack", 262, "One process, four threads",
           box(16, 46, 308, 200, "", "grey"), box(28, 60, 284, 48, "Shared: code, globals, heap", "blue"),
           *[wire(f"M{61 + 73 * k} 108V134") + box(28 + 73 * k, 134, 65, 42, f"T{k}", "teal") + box(28 + 73 * k, 184, 65, 42, "stack", "copper", 13) for k in range(4)]))
save("l04-ch01-flag",
     panel("Compiled with the OpenMP flag, the pragma makes four threads print", 214, "gcc -fopenmp", box(90, 46, 160, 36, "one thread", "copper"), wire("M170 82V104M52 118V104H288V118"),
           *[box(20 + 78.7 * k, 118, 64, 36, f"T{k}", "teal") for k in range(4)], mid(170, 186, "Hello World! printed 4 times")),
     panel("Compiled without the flag, the pragma is ignored and one thread prints", 214, "gcc (no flag)", box(90, 46, 160, 36, "one thread", "copper"), wire("M170 82V118"), arrow(170, 118),
           box(90, 118, 160, 36, "same thread", "copper"), mid(170, 186, "Hello World! printed once")))

# 4.2 Fork-join
def regions():
    s = wire("M16 100H324", COPPER)
    for x, n in ((48, 3), (140, 4), (238, 2)):
        ys = [100 + 26 * k for k in range(n)]
        s += "".join(wire(f"M{x} 100L{x + 12} {y}H{x + 50}L{x + 62} 100", TEAL) for y in ys[1:]) + mid(x + 31, 86, f"team of {n}", size=13)
    return s
save("l04-ch02-forkjoin",
     panel("The master thread forks a team of four, all threads wait at the barrier, and the master carries on", 240, "One parallel region",
           wire("M16 90H70M262 90H324", COPPER), say(16, 76, "master", size=13),
           *[wire(f"M70 90L96 {y}M236 {y}L262 90", TEAL) + box(96, y - 15, 140, 30, f"thread {k}", "copper" if k == 0 else "teal", 14) for k, y in enumerate((75, 115, 155, 195))],
           mid(44, 128, "fork", True), mid(298, 128, "join", True), say(16, 226, "time runs to the right", size=13)),
     panel("One master line with three parallel regions, of three, four and two threads", 240, "A whole program", regions(), say(16, 226, "time runs to the right", size=13)))

def timeline(title, alt, t0, fork, threads, join):
    X = lambda t: 44 + (t - t0) * 2.08
    s = "".join(dash(f"M{X(v):.1f} 58V218", c) for v, c in ((fork, COPPER), (join, COPPER)))
    for k, (a, b) in enumerate(threads):
        y = 66 + 38 * k
        s += say(16, y + 19, f"T{k}", True) + box(round(X(a), 1), y, round((b - a) * 2.08, 1), 28, "", "teal")
        if join - b > 1: s += box(round(X(b), 1), y, round((join - b) * 2.08, 1), 28, "wait" if join - b > 20 else "", "grey", 13)
    return panel(alt, 262, title, s, mid(X(fork), 236, "fork", size=13), mid(X(join), 236, "join", size=13), mid(X(fork) + 8, 252, f"{fork:.1f} ms", size=12), mid(X(join) - 8, 252, f"{join:.1f} ms", size=12))
save("l04-ch02-timeline",
     timeline("Region 1", "Region 1: threads 0 to 2 finish early and wait until thread 3 finishes", 53.427, 53.427, [(54.090, 87.376), (54.161, 116.107), (54.092, 145.827), (54.174, 177.434)], 177.502),
     timeline("Region 2", "Region 2: thread 0 starts six milliseconds late, and again everyone waits for thread 3", 227.408, 227.408, [(233.629, 264.401), (227.530, 288.519), (227.530, 318.203), (227.450, 342.171)], 342.226))

# 4.3 Number of threads
cpus = "".join(box(20 + 154 * c, 126, 146, 84, "", "grey") + mid(93 + 154 * c, 200, f"Core {c}") + "".join(box(28 + 154 * c + 66 * h, 134, 62, 40, f"CPU {2 * c + h}", "blue", 14) for h in range(2)) for c in range(2))
save("l04-ch03-cpus",
     panel("A team of four threads has one logical CPU each", 230, "Default: a team of 4", *[box(39 + (66 if k % 2 else 0) + 154 * (k // 2), 52, 40, 36, f"T{k}", "teal", 14) + wire(f"M{59 + (66 if k % 2 else 0) + 154 * (k // 2)} 88V134") for k in range(4)], cpus),
     panel("A team of six threads must take turns on four logical CPUs", 230, "OMP_NUM_THREADS=6", *[box(28 + 49 * k, 52, 40, 36, f"T{k}", "teal", 14) for k in range(6)], mid(170, 112, "six threads take turns"), cpus))
save("l04-ch03-precedence",
     panel("Precedence from strongest to weakest: num_threads clause, omp_set_num_threads, OMP_NUM_THREADS, the default", 262, "Strongest first",
           *[box(16, 46 + 52 * k, 308, 40, f"{k + 1}. {t}", i, 14) for k, (t, i) in enumerate((("num_threads(n) clause", "teal"), ("omp_set_num_threads(n)", "copper"), ("OMP_NUM_THREADS", "blue"), ("default of the implementation", "grey")))]),
     panel("The setting in precedence.c goes from 2 to 3, region A gets 5 from its clause, region B gets 3", 262, "What precedence.c does",
           *[box(272, 46 + 52 * k, 52, 40, n, i) + say(16, 63 + 52 * k, a, True, size=13) + say(16, 81 + 52 * k, b, size=13) for k, (a, b, n, i) in enumerate((("program starts", "setting from the environment", 2, "blue"), ("omp_set_num_threads(3)", "replaces the setting", 3, "copper"), ("region A, num_threads(5)", "clause, this region only", 5, "teal"), ("region B, no clause", "uses the setting again", 3, "copper")))]))

# 4.4 Data clauses
xs = [20 + 78.7 * k for k in range(4)]
def scope(title, alt, top, ink, inside, link):
    s = box(120, 46, 100, 36, top, ink)
    if inside: s += "".join(link(x + 32) + box(x, 124, 64, 36, inside, ink) for x in xs)
    else: s += wire("M170 82V104M52 104H288") + "".join(wire(f"M{x + 32} 104V178") for x in xs)
    return panel(alt, 226, title, s, *[box(x, 178, 64, 32, f"T{k}", "grey", 14) for k, x in enumerate(xs)])
save("l04-ch04-scope",
     scope("shared(b): one box", "Every thread is connected to the single variable b", "b", "blue", "", None),
     scope("private(a): new, empty boxes", "Each thread has its own a with an unknown value, not connected to the outer a, which is 10", "a = 10", "copper", "a = ?", lambda x: ""),
     scope("firstprivate(c): copies", "Each thread has its own c, filled with the outer value 5", "c = 5", "teal", "c = 5", lambda x: wire(f"M170 82V102M{min(x, 170)} 102H{max(x, 170)}M{x} 102V124") + arrow(x, 124)),
     panel("After the region a is still 10, b is 8 and c is still 5", 226, "After the region", *[box(20 + 104 * k, 70, 92, 44, t, i) for k, (t, i) in enumerate((("a = 10", "copper"), ("b = 8", "blue"), ("c = 5", "teal")))],
           *[mid(66 + 104 * k, 142, a, size=13) + mid(66 + 104 * k, 160, b, size=13) for k, (a, b) in enumerate((("the original,", "untouched"), ("written by", "thread 0"), ("the original,", "untouched")))]))
save("l04-ch04-if",
     panel("When is_parallel is 1 the region gets a team of eight", 170, "is_parallel = 1: team of 8", box(110, 46, 120, 34, "master", "copper"), wire("M170 80V100M33 116V100H307V116"), *[wire(f"M{33 + 39.14 * k:.1f} 100V116") + box(round(16 + 39.14 * k, 1), 116, 34, 34, k, "copper" if k == 0 else "teal") for k in range(8)]),
     panel("When is_parallel is 0 the region runs with a team of one", 170, "is_parallel = 0: team of 1", box(110, 46, 120, 34, "master", "copper"), wire("M170 80V116"), arrow(170, 116), box(153, 116, 34, 34, 0, "copper")))

# 4.5 The area under the curve
def area(n, alt, title):
    X, Y, f = lambda x: 44 + 268 * x, lambda y: 222 - 42 * y, lambda x: 4 / (1 + x * x)
    s = "".join(f'<rect x="{X(i / n):.1f}" y="{Y(f((i + .5) / n)):.1f}" width="{268 / n:.1f}" height="{42 * f((i + .5) / n):.1f}" fill="{INK["teal"][0]}" stroke="{TEAL}"/>' for i in range(n))
    s += wire("M" + "L".join(f"{X(k / 40):.1f} {Y(f(k / 40)):.1f}" for k in range(41)), COPPER) + wire("M44 44V222H318")
    s += "".join(say(36, Y(v) + 5, v, anchor="end", size=13) for v in (0, 2, 4)) + "".join(mid(X(v), 240, t, size=13) for v, t in ((0, "0"), (.5, "0.5"), (1, "1")))
    s += "".join(f'<circle cx="{X((i + .5) / n):.1f}" cy="{Y(f((i + .5) / n)):.1f}" r="3.5" fill="{COPPER}"/>' for i in range(n)) + mid(178, 258, "x", size=13)
    return panel(alt, 270, title, s)
save("l04-ch05-area", area(4, "Four rectangles under the curve four over one plus x squared", "4 rectangles: 3.1468"), area(8, "Eight rectangles follow the curve more closely", "8 rectangles: 3.1429"))

# 4.6 Method I
inks = ["teal", "copper", "blue", "grey"]
save("l04-ch06-cyclic",
     panel("Ten rectangles dealt to four threads in turn: thread 0 takes 0, 4 and 8, and so on", 250, "Dealing 10 rectangles", *[box(20 + 30 * i, 48, 28, 36, i, inks[i % 4], 14) for i in range(10)],
           *[say(20, 121 + 34 * k, f"thread {k}", True) + "".join(box(110 + 40 * j, 102 + 34 * k, 34, 28, i, inks[k], 14) for j, i in enumerate(range(k, 10, 4))) for k in range(4)]),
     panel("Each thread adds into its own element of the sum array, and the master adds the elements afterwards", 250, "One slot of sum per thread", *[box(x, 48, 64, 34, f"T{k}", inks[k]) + wire(f"M{x + 32} 82V116") + arrow(x + 32, 116) + box(x, 116, 64, 38, f"sum[{k}]", inks[k], 14) + wire(f"M{x + 32} 154V170") for k, x in enumerate(xs)],
           wire("M52 170H288M170 170V194"), arrow(170, 194), box(60, 194, 220, 38, "master: pi = step × total", "copper", 14)))

# 4.7 Caches and false sharing
def coherent(title, alt, bad):
    s = box(20, 48, 140, 34, "Core 0: x = 7", "teal", 14) + box(180, 48, 140, 34, "Core 1: z1 = 4 × x", "teal", 14)
    s += box(20, 100, 140, 40, "cache: x = 7", "copper", 14) + box(180, 100, 140, 40, "cache: x = 2" if bad else "cache: x = 7", "grey" if bad else "copper", 14) + wire("M90 82V100M250 82V100")
    if not bad: s += wire("M90 140V160H250V146", COPPER) + f'<path d="M245 149L250 141L255 149" fill="none" stroke="{COPPER}" stroke-width="2"/>' + mid(170, 178, "old copy invalid: fetch the line", size=13)
    else: s += mid(250, 160, "old copy still used", size=13)
    return panel(alt, 226, title, s, mid(170, 208, f"z1 = {8 if bad else 28}", True))
save("l04-ch07-coherence", coherent("Without coherence", "Core 1 uses its old copy of x and computes 8", True), coherent("With coherence", "The old copy is invalid, core 1 fetches the new line and computes 28", False))
def cells(y, first, used, n=8): return "".join(box(20 + 37.5 * i, y, 36, 30, t, inks[k] if t != "" else "grey", 13) for i in range(n) for t, k in [used.get(i, ("", 3))])
save("l04-ch07-lines",
     panel("Method I: the four sums sit side by side in one 64-byte line", 262, "sum[4]: one shared line", *[box(20 + 75 * k, 50, 66, 34, f"T{k}", inks[k]) + wire(f"M{53 + 75 * k} 84L{38 + 37.5 * k} 122") for k in range(4)], cells(122, 0, {k: (f"s{k}", k) for k in range(4)}), wire("M20 162V170H318V162"), mid(170, 192, "one cache line, 64 bytes"), mid(170, 228, "each write claims the whole line", size=14)),
     panel("Padded: each sum starts its own 64-byte line", 262, "sum[4][8]: a line each", *[say(20, 58 + 50 * k, f"T{k} line", size=13) + cells(64 + 50 * k, 0, {0: (f"s{k}", k)}) for k in range(4)]))

# 4.8 The race
def steps(title, alt, rows, result):
    s = say(20, 56, "thread 0", True) + say(136, 56, "thread 1", True) + mid(298, 56, "sum", True) + "".join(mid(298, 87 + 30 * i, v) for i, (_, _, v) in enumerate(rows))
    return panel(alt, 286, title, s, *[box(20 if w == 0 else 136, 68 + 30 * i, 108, 26, t, "teal" if w == 0 else "copper", 14) for i, (w, t, _) in enumerate(rows)], mid(170, 270, result, True))
save("l04-ch08-lost",
     steps("One after the other", "Thread 0 finishes its three steps before thread 1 starts, and sum becomes 15", [(0, "load 10", 10), (0, "add 3", 10), (0, "store 13", 13), (1, "load 13", 13), (1, "add 2", 13), (1, "store 15", 15)], "Both additions count: 15"),
     steps("Overlapping", "Both threads load 10, thread 0 stores 13 and thread 1 overwrites it with 12", [(0, "load 10", 10), (1, "load 10", 10), (0, "add 3", 10), (1, "add 2", 10), (0, "store 13", 13), (1, "store 12", 12)], "The 3 is lost: 12"))
def slices(title, alt, lanes, result):
    s = ""
    for k, (a, b, lo, st) in enumerate(lanes):
        y = 62 + 44 * k
        s += say(16, y + 19, f"T{k}", True) + box(a, y, b - a, 28, f"load {lo}, store {st}", "teal", 13)
    return panel(alt, 262, title, s, mid(170, 250, result, True))
save("l04-ch08-slices",
     slices("All four load 0", "All threads load 0 at the start, so only the last store survives", [(44, 230, 0, 1), (48, 262, 0, 1), (46, 244, 0, 1), (52, 290, 0, 1)], "last store: 1 quarter of pi"),
     slices("Thread 3 starts late", "Thread 3 loads after thread 0 has stored, so two slices survive", [(44, 176, 0, 1), (48, 220, 0, 1), (46, 204, 0, 1), (184, 324, 1, 2)], "last store: 2 quarters of pi"))

# 4.9 Synchronisation
def queue():
    s = ""
    for k in range(4):
        y, a = 58 + 40 * k, 200 + 28 * k
        s += say(16, y + 19, f"T{k}", True) + box(44, y, 154, 28, "big_job", "teal", 14) + (box(200, y, 28 * k - 2, 28, "", "grey") if k else "") + box(a, y, 26, 28, "", "copper")
    return s
def everystep():
    s, order = "", [0, 1, 2, 3, 1, 0, 3, 2]
    for k in range(4):
        y = 58 + 40 * k
        s += say(16, y + 19, f"T{k}", True) + box(44, y, 272, 28, "", "grey") + "".join(box(44 + 34 * i, y, 34, 28, "", "copper") for i, o in enumerate(order) if o == k)
    return s
legend = lambda items: "".join(box(x, 226, 14, 14, "", i) + say(x + 20, 238, t, size=13) for x, i, t in items)
save("l04-ch09-critical",
     panel("The big jobs run in parallel and only the short updates take turns", 254, "One update per thread", queue(), legend(((16, "teal", "work"), (92, "copper", "in critical"), (196, "grey", "waiting")))),
     panel("When every addition is a critical section, three of the four threads are always waiting", 254, "Every addition protected", everystep(), legend(((16, "copper", "in critical"), (120, "grey", "waiting")))))
def bar(title, alt, wait, vals):
    s, X = "", lambda t: 44 + t * 2.6
    if wait: s += wire("M253 50V214", COPPER)
    for k in range(4):
        y, e_ = 58 + 40 * k, X(20 * (k + 1))
        s += say(16, y + 19, f"T{k}", True) + box(44, y, e_ - 44, 28, f"A[{k}]", "teal", 14) + (box(e_, y, 252 - e_, 28, "wait" if k < 3 else "", "grey", 13) if wait and k < 3 else "")
        s += box(256 if wait else e_ + 2, y, 66, 28, f"B = {vals[k]}", "blue" if wait or k == 3 else "copper", 14)
    return panel(alt, 254, title, s, say(16, 238, "the line is the barrier" if wait else "copper: wrong value", size=13))
save("l04-ch09-barrier",
     bar("With the barrier", "Every thread waits until all A values are written, and all B values are right", True, (30, 50, 70, 50)),
     bar("Without the barrier", "Threads 0, 1 and 2 compute B before the neighbour's A is written", False, (10, 20, 30, 50)))

# 4.10 Recap
save("l04-ch10-dot",
     panel("Eight products dealt to three threads", 250, "Deal out the products", *[box(20 + 38 * i, 48, 35, 32, p, inks[i % 3], 14) + mid(37.5 + 38 * i, 98, i, size=13) for i, p in enumerate((2, 2, 6, 4, 10, 6, 14, 8))],
           *[say(20, 137 + 38 * k, t, True) for k, t in enumerate(("T0: 2 + 4 + 14 = 20", "T1: 2 + 10 + 8 = 20", "T2: 6 + 6 = 12"))]),
     panel("Each thread adds its local sum into total once, inside a critical section", 250, "Combine, one at a time", *[box(20 + 104 * k, 48, 92, 40, f"local = {v}", inks[k], 14) + wire(f"M{66 + 104 * k} 88V116") + arrow(66 + 104 * k, 116) for k, v in enumerate((20, 20, 12))], box(20, 116, 300, 40, "critical: total += local", "grey"), wire("M170 156V188"), arrow(170, 188), box(100, 188, 140, 40, "total = 52", "copper")))
