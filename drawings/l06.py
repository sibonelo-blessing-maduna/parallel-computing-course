"""Lecture 6 diagrams."""
from figures import *

TEAL, COPPER, BLUE, GREY = "#3a9f86", "#c98a52", "#5b8fd9", "#5a5d63"
mid = lambda x, y, text, name=False, size=15: say(x, y, text, name, "middle", size)
dash = lambda d, ink=GREY: f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="2" stroke-dasharray="4 4"/>'
inks = ["teal", "copper", "blue", "grey"]

# 6.1 Sections
save("l06-ch01-blocks",
     panel("omp for gives four threads the same loop body on four different quarters of sixteen iterations", 226, "omp for: same code, different data",
           *[say(16, 71 + 42 * k, f"T{k}", True) + box(48, 50 + 42 * k, 88, 32, "work(i)", "teal", 14) + box(144, 50 + 42 * k, 180, 32, f"i = {4 * k} to {4 * k + 3}", "grey", 14) for k in range(4)]),
     panel("sections gives three threads three different blocks of code, and the fourth thread has nothing to do", 226, "sections: different code",
           *[say(16, 71 + 42 * k, f"T{k}", True) + box(48, 50 + 42 * k, 276, 32, t, i, 14) for k, (t, i) in enumerate((("read_input()", "teal"), ("build_table()", "copper"), ("draw_picture()", "blue"), ("no section left: waits", "grey")))]))
step = lambda x, y, w, t, ink, size=14: box(x, y, w, 34, t, ink, size)
save("l06-ch01-copies",
     panel("Two threads run one section each. Each thread's copy goes from 0 to 1, so both print 1", 246, "Two threads: prints 1 and 1",
           *[step(16 + 158 * k, 48, 150, f"T{k}: copy = 0", i) + wire(f"M{91 + 158 * k} 82V102") + arrow(91 + 158 * k, 102) + step(16 + 158 * k, 102, 150, f"section {k + 1}: copy++", "grey") + wire(f"M{91 + 158 * k} 136V156") + arrow(91 + 158 * k, 156) + step(16 + 158 * k, 156, 150, "prints 1", i) for k, i in enumerate(("teal", "copper"))]),
     panel("One thread runs both sections. Its single copy goes from 0 to 1 and then to 2, so it prints 1 and then 2", 246, "One thread: prints 1, then 2",
           step(16, 48, 150, "T0: copy = 0", "teal"), wire("M91 82V102"), arrow(91, 102), step(16, 102, 150, "section 1: copy++", "grey"), wire("M166 119H182"), step(182, 102, 142, "prints 1", "teal"),
           wire("M91 136V156"), arrow(91, 156), step(16, 156, 150, "section 2: copy++", "grey"), wire("M166 173H182"), step(182, 156, 142, "prints 2", "teal"), say(16, 220, "The same copy is used twice.", size=14)))
S = 0.72
def leave(title, alt, ends, note, wait):
    s = ""
    for k, (e, name) in enumerate(zip(ends, ("section 1", "section 2", "section 3", "no section"))):
        y, w = 50 + 38 * k, round(e * S, 1)
        s += say(16, y + 19, name, size=14)
        if w > 1: s += box(94, y, w, 28, "", "teal")
        if wait and 296 - e > 2: s += box(94 + w, y, round((295.8 - e) * S, 1), 28, "wait", "grey", 13)
    return panel(alt, 250, title, s, wire("M94 208H316"), *[wire(f"M{94 + v * S:g} 208v5") + mid(94 + v * S, 228, v, size=13) for v in (0, 100, 200, 300)], say(16, 228, "ms", size=13), *note)
save("l06-ch01-wait",
     leave("With the barrier", "With the barrier all four threads leave at about 296 milliseconds. Three of them spend part of that time waiting", (98.5, 197.5, 295.6, 0), (), True),
     leave("With nowait", "With nowait the threads leave at 0.1, 98.8, 197.9 and 296.0 milliseconds", (98.8, 197.9, 296, 0),
           (say(174, 69, "leaves at 98.8", size=13), say(245, 107, "at 197.9", size=13), say(102, 183, "leaves at 0.1", size=13)), False))

# 6.2 Quicksort with sections
cells = lambda y, vals, ink: "".join(box(18 + 38 * i, y, 36, 36, v, ink(i), 16) + mid(36 + 38 * i, y + 54, i, size=12) for i, v in enumerate(vals))
save("l06-ch02-partition",
     panel("Before: 5 2 8 1 9 3 7 4. The last element, 4, is the pivot", 160, "Before", cells(58, (5, 2, 8, 1, 9, 3, 7, 4), lambda i: "copper" if i == 7 else "grey"), mid(302, 138, "pivot", True, 13)),
     panel("After: 2 1 3, then the pivot 4 at index 3, then 9 8 7 5", 160, "After: q = 3", cells(58, (2, 1, 3, 4, 9, 8, 7, 5), lambda i: "teal" if i < 3 else "copper" if i == 3 else "blue"), mid(74, 138, "at most 4", True, 13), mid(150, 138, "pivot", True, 13), mid(245, 138, "greater than 4", True, 13)))
def teams(title, alt, counts, ink, foot):
    s = ""
    for k, n in enumerate(counts):
        y, w = 48 + 40 * k, 212 / n
        s += say(16, y + 19, f"level {k + 1}", size=14) + "".join(box(round(74 + i * w, 1), y, round(w - 3, 1), 28, "T" if n < 9 else "", ink) for i in range(n)) + say(324, y + 19, n, True, "end")
    return panel(alt, 246, title, s, say(16, 228, foot, size=13))
save("l06-ch02-teams",
     teams("Nesting off", "With nesting off there are two threads at every level", (2, 2, 2, 2), "teal", "Below level 1 every team has one thread."),
     teams("Nesting on, no limit", "With nesting on and no limit the number of threads doubles at each level: 2, 4, 8, 16", (2, 4, 8, 16), "copper", "The number of threads can double each time."))

# 6.3 Tasks
save("l06-ch03-pool",
     panel("Packaging: thread T0 meets two task constructs and puts two packages, soccer and match, among the waiting tasks", 236, "1. Packaging",
           box(100, 46, 140, 34, "T0, in single", "teal", 14), wire("M170 80V104"), arrow(170, 104), box(16, 104, 308, 112, "", "grey"), say(28, 124, "waiting tasks", size=13),
           *[box(28 + 146 * k, 134, 138, 70, "", "copper") + mid(97 + 146 * k, 154, t, True, 14) + mid(97 + 146 * k, 173, "code + data", size=13) + mid(97 + 146 * k, 192, "+ settings", size=13) for k, t in enumerate(("soccer", "match"))]),
     panel("Execution: any thread of the team may take a waiting task", 236, "2. Execution",
           box(16, 46, 308, 76, "", "grey"), say(28, 66, "waiting tasks", size=13), box(28, 76, 138, 34, "soccer", "copper", 14), box(174, 76, 138, 34, "match", "copper", 14),
           wire("M170 122V146M50 146H290"), *[wire(f"M{50 + 80 * k} 146V168") + arrow(50 + 80 * k, 168) + box(20 + 80 * k, 168, 60, 34, f"T{k}", "teal") for k in range(4)], mid(170, 222, "any thread may take one", size=13)))
def graph(title, alt, names, last=None):
    ws = [100, 100] if len(names) == 2 else [82, 82, 126]; xs = [115, 225] if len(names) == 2 else [57, 149, 263]
    s = box(140, 46, 60, 32, "A", "teal") + wire(f"M170 78V96M{xs[0]} 96H{xs[-1]}")
    for x, w, (t, ink) in zip(xs, ws, names):
        s += wire(f"M{x} 96V114M{x} 146V164") + arrow(x, 114) + box(x - w / 2, 114, w, 32, t, ink, 13)
    s += wire(f"M{xs[0]} 164H{xs[-1]}M170 164V182") + arrow(170, 182)
    if last: s += box(100, 182, 140, 30, "taskwait", "grey", 14) + wire("M170 212V230") + arrow(170, 230) + box(100, 230, 140, 32, last, "teal", 13) + wire("M170 262V280") + arrow(170, 280) + box(60, 280, 220, 30, "barrier at end of single", "grey", 14)
    else: s += box(60, 182, 220, 30, "barrier at end of single", "grey", 14)
    return s, title, alt
T3 = [("soccer", "copper"), ("match", "copper"), ("is fun to watch", "teal")]
def gpanel(h, args): return panel(args[2], h, args[1], args[0])
save("l06-ch03-order",
     gpanel(230, graph("Example 6: two orders", "Example 6: A comes first, then soccer and match in either order, then the barrier", T3[:2])),
     gpanel(230, graph("Example 7: six orders", "Example 7: A comes first, then soccer, match and is fun to watch in any order, then the barrier", T3)))

# 6.4 Linked list
nx = [18 + 80 * i for i in range(4)]
nodes = "".join(box(x, 50, 62, 32, f"node {i}", "blue", 13) + (wire(f"M{x + 62} 66H{x + 80}") if i < 3 else "") for i, x in enumerate(nx))
save("l06-ch04-capture",
     panel("Each task has its own copy of p. Task 0 points to node 0, task 1 to node 1, and so on", 236, "p is firstprivate in the task", nodes,
           *[wire(f"M{x + 31} 148V84") + wire(f"M{x + 26} 92L{x + 31} 84L{x + 36} 92") + box(x, 148, 62, 52, "", "teal") + mid(x + 31, 169, f"task {i}", True, 13) + mid(x + 31, 189, "own p", size=13) for i, x in enumerate(nx)], mid(170, 222, "copied when the task is created", size=13)),
     panel("All four tasks read the one shared p, which is already NULL", 236, "p is shared", nodes, box(110, 100, 120, 32, "p = NULL", "copper", 14),
           wire("M49 156V148H289V156M129 148V156M209 148V156M170 148V134"), wire("M165 142L170 134L175 142"), *[box(x, 156, 62, 32, f"task {i}", "teal", 13) for i, x in enumerate(nx)], mid(170, 222, "read when the task runs", size=13)))
runs = [l.strip() for l in (HERE.parent / "Lecture 06/Video Lecture/ch04-task-list/code/list_map.txt").read_text().splitlines() if l.strip().isdigit()][:2]
save("l06-ch04-map", *[panel(f"Run {r + 1}: the thread that processed each of the 64 nodes. No fixed pattern", 278, f"Run {r + 1}",
     *[box(30 + 35 * (i % 8), 46 + 27 * (i // 8), 33, 25, d, inks[int(d)], 13) for i, d in enumerate(run)]) for r, run in enumerate(runs)])

# 6.5 Taskwait
save("l06-ch05-taskwait",
     gpanel(330, graph("Example 7", "Example 7: soccer, match and is fun to watch can come in any order after A", T3)),
     gpanel(330, graph("Example 8", "Example 8: soccer and match finish before taskwait lets the thread print is fun to watch", T3[:2], "is fun to watch")))
def line(title, alt, G, wait, name, extra):
    X = lambda t: round(84 + t * 4.4, 1)
    return panel(alt, 214, title, say(16, 70, "task A", size=14), box(X(0), 50, 7, 30, "", "teal"), say(16, 110, "task G", size=14), box(88, 90, round(X(G) - 88, 1), 30, "G works for 50 ms", "copper", 14),
                 say(16, 150, "creator", size=14), box(X(0), 130, round(X(wait) - X(0), 1), 30, "" if wait < 9 else "waits", "grey", 14), *extra(X), wire("M84 174H322"), *[wire(f"M{X(v)} 174v5") + mid(X(v), 195, v, size=13) for v in (0, 10, 20, 30, 40, 50)], say(16, 195, "ms", size=13))
save("l06-ch05-grandchild",
     line("taskwait: does not wait for G", "With taskwait the creator carries on at 1.3 milliseconds, and the grandchild finishes at 51.2", 51.2, 1.3, "", lambda X: [say(100, 150, "taskwait returned at 1.3 ms", size=13)]),
     line("taskgroup: waits for G", "With taskgroup the creator waits until 51.8 milliseconds, just after the grandchild finishes at 51.7", 51.7, 51.8, "", lambda X: []))
def tree(title, alt, order, ink):
    turn = {n: k + 1 for k, n in enumerate(order)}
    pos = {i + 2 ** d - 1: (16 + 308 * (i + .5) / 2 ** d, 62 + 56 * d) for d in range(4) for i in range(2 ** d)}
    s = "".join(wire(f"M{pos[(i - 1) // 2][0]:g} {pos[(i - 1) // 2][1]}L{pos[i][0]:g} {pos[i][1]}", GREY) for i in range(1, 15))
    return panel(alt, 260, title, s, *[box(x - 16, y - 14, 32, 28, turn[i], ink, 14) for i, (x, y) in pos.items()])
save("l06-ch05-tree",
     tree("Example 9: no taskwait", "In one run of Example 9 the root was processed first and the leaves later", (0, 1, 4, 3, 9, 10, 7, 8, 2, 5, 6, 11, 13, 12, 14), "copper"),
     tree("Example 10: taskwait", "In one run of Example 10 every node was processed after both of its children, and the root was last", (10, 14, 12, 9, 11, 4, 13, 5, 8, 7, 6, 2, 3, 1, 0), "teal"))

# 6.6 Clauses
mk = lambda x, y, w=22: box(x, y, w, 32, "", "blue")
save("l06-ch06-if",
     panel("With if(0) the creating thread makes a task and runs it at once, then makes the next", 196, "if(0): run at once", say(16, 72, "T0", True), say(16, 118, "T1", True),
           *[mk(46 + 92 * k, 52) + box(70 + 92 * k, 52, 66, 32, f"task {k}", "teal", 13) for k in range(3)], box(46, 98, 274, 32, "nothing to take", "grey", 13), box(16, 156, 18, 18, "", "blue"), say(42, 170, "making a task", size=13)),
     panel("With if(1) the creating thread makes three tasks in a row, then both threads run them", 196, "if(1): may be deferred", say(16, 72, "T0", True), say(16, 118, "T1", True),
           *[mk(46 + 24 * k, 52) for k in range(3)], box(120, 52, 66, 32, "task 1", "teal", 13), box(72, 98, 66, 32, "task 0", "teal", 13), box(140, 98, 66, 32, "task 2", "teal", 13), box(16, 156, 18, 18, "", "blue"), say(42, 170, "making a task", size=13)))
def depths(title, alt, row, legend=3):
    s = ""
    for d in range(1, 6):
        n, y = 2 ** d, 48 + 36 * (d - 1); w = 236 / n
        s += say(16, y + 18, f"depth {d}", size=13) + "".join(box(round(82 + i * w, 1), y, round(w - 1.6, 1), 26, "", row(d)) for i in range(n))
    return panel(alt, 292, title, s, *[box(16, 234 + 24 * k if k < 2 else 234, 16, 16, "", i) if k < 2 else box(180, 234, 16, 16, "", i) for k, i in enumerate(("teal", "copper", "blue")[:legend])], say(40, 247, "ordinary", size=13), *([say(40, 271, "final, still deferred", size=13), say(204, 247, "included", size=13)] if legend == 3 else []))
save("l06-ch06-final",
     depths("final from depth 3", "With final from depth three, the tasks at depths one and two are ordinary, those at depth three are final but deferred, and those at depths four and five are included", lambda d: "teal" if d < 3 else "copper" if d == 3 else "blue"),
     depths("no final clause", "Without the clause the tasks at all five depths are ordinary", lambda d: "teal", 1))

# 6.7 Fibonacci
P = {"4": (170, 62, 4), "3": (100, 122, 3), "2b": (264, 122, 2), "2": (58, 182, 2), "1c": (142, 182, 1), "1b": (226, 182, 1), "0b": (302, 182, 0), "1": (36, 242, 1), "0": (90, 242, 0)}
E = [("4", "3"), ("4", "2b"), ("3", "2"), ("3", "1c"), ("2b", "1b"), ("2b", "0b"), ("2", "1"), ("2", "0")]
def fib(title, alt, ink, keep):
    s = "".join(wire(f"M{P[a][0]} {P[a][1]}L{P[b][0]} {P[b][1]}", GREY) for a, b in E if b in keep)
    return s + "".join(box(P[k][0] - 24, P[k][1] - 16, 48, 32, f"fib({P[k][2]})", ink(k), 12) for k in P if k in keep), title, alt
save("l06-ch07-tree",
     gpanel(276, fib("Task per call: 8 tasks", "The call tree of fib of 4 has nine calls. All but the first are tasks", lambda k: "blue" if k == "4" else "teal", P)),
     panel("With a cutoff of three there are only four tasks, and three of them call the serial function", 276, "Cutoff of 3: 4 tasks", fib("", "", lambda k: "blue" if k == "4" else "teal" if k == "3" else "copper", ("4", "3", "2b", "2", "1c"))[0],
           box(16, 214, 16, 16, "", "teal"), say(40, 227, "task that makes more tasks", size=13), box(16, 240, 16, 16, "", "copper"), say(40, 253, "task that calls fib_serial", size=13)))
def rows(title, alt, data):
    s = ""
    for k, (name, bars) in enumerate(data):
        y = 50 + 36 * k
        s += say(16, y + 19, name, True) + "".join(box(x, y, w, 28, t, i, 13) for x, w, t, i in bars)
    return panel(alt, 214, title, s, say(16, 204, "time runs to the right", size=13))
save("l06-ch07-pool",
     rows("Sections, depth 2: four fixed parts", "With sections each thread gets one fixed part, and threads with small parts wait", [("T0", [(48, 270, "large part", "teal")]), ("T1", [(48, 150, "part", "teal"), (200, 118, "wait", "grey")]), ("T2", [(48, 80, "part", "teal"), (130, 188, "wait", "grey")]), ("T3", [(48, 44, "part", "teal"), (94, 224, "wait", "grey")])]),
     rows("Tasks: one shared pool", "With tasks each thread takes another task when it finishes one, and all finish at about the same time", [(f"T{r}", [(x, w - 2, "", "teal") for x, w in zip([48 + sum(ws[:i]) for i in range(len(ws))], ws)]) for r, ws in enumerate(([30, 42, 20, 46], [44, 24, 38, 30], [22, 36, 30, 28, 20], [36, 20, 28, 52]))]))

# 6.8 Recap
save("l06-ch08-choose",
     panel("A loop with a known count: omp for. A few fixed, different blocks: sections. Work found as you go: tasks", 250, "What kind of work is it?",
           *[say(16, 66 + 66 * k, a, True, size=14) + say(16, 85 + 66 * k, b, size=13) + box(206, 50 + 66 * k, 118, 42, c, i, 14) for k, (a, b, c, i) in enumerate((("A counted loop", "length known at the start", "omp for", "teal"), ("Different blocks", "a few, fixed in the code", "sections", "copper"), ("Work found on the way", "lists, trees, recursion", "task", "blue")))]),
     panel("taskwait waits for children. taskgroup waits for children and all their descendants. A barrier waits for all tasks of the team", 250, "What waits for which tasks?",
           *[box(16, 50 + 66 * k, 104, 42, a, "grey", 14) + say(132, 67 + 66 * k, b, True, size=14) + say(132, 86 + 66 * k, c, size=13) for k, (a, b, c) in enumerate((("taskwait", "children", "of the current task"), ("taskgroup", "all descendants", "made inside the group"), ("barrier", "every task", "the team has created")))]))
V = {1: 5, 2: 3, 3: 8, 4: 1, 5: 4, 6: 7, 7: 2}
SUM = {n: V[n] for n in V}
for n in (3, 2, 1): SUM[n] += SUM[2 * n] + SUM[2 * n + 1]
def small(title, alt, vals, ink):
    pos = {i + 2 ** d: (16 + 308 * (i + .5) / 2 ** d, 66 + 62 * d) for d in range(3) for i in range(2 ** d)}
    return panel(alt, 220, title, *[wire(f"M{pos[i // 2][0]:g} {pos[i // 2][1]}L{pos[i][0]:g} {pos[i][1]}", GREY) for i in range(2, 8)], *[box(x - 24, y - 16, 48, 32, vals[i], ink) for i, (x, y) in pos.items()])
save("l06-ch08-tree", small("Value in each node", "A tree of seven nodes: 5 at the root, then 3 and 8, then 1, 4, 7 and 2", V, "copper"),
     small("Sum that each call returns", f"The sums returned: {SUM[1]} at the root, {SUM[2]} and {SUM[3]} below it, and the leaves 1, 4, 7 and 2", SUM, "teal"))
