"""Lecture 7 diagrams."""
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


# 7.1 Message passing
save("l07-ch01-model",
     panel("Two threads in one process: thread 1 writes x and thread 2 reads the same x", 250, "Threads: one memory",
           box(16, 46, 308, 186, "", "grey"), mid(170, 66, "one process", size=13), box(40, 78, 100, 40, "Thread 1", "teal"), box(200, 78, 100, 40, "Thread 2", "teal"),
           box(40, 172, 260, 44, "x = 42", "blue"), line(90, 118, 90, 171), say(102, 150, "write"), line(250, 172, 250, 119), say(238, 150, "read", anchor="end")),
     panel("Two processes, each with its own memory: the value travels from process 0 to process 1 as a message", 250, "Processes: separate memories",
           *[box(16 + 200 * k, 46, 108, 186, "", "grey") + mid(70 + 200 * k, 66, f"process {k}", size=13) + box(24 + 200 * k, 78, 92, 40, "Program", "teal") + box(24 + 200 * k, 172, 92, 44, "x = 42", "blue") + wire(f"M{70 + 200 * k} 118V172") for k in range(2)],
           line(116, 98, 222, 98, COPPER), mid(170, 122, "message", True, 13)))
save("l07-ch01-address",
     panel("Four processes each have a variable x at the same address: rank 0 holds 42 and ranks 1, 2 and 3 hold 0", 210, "Same address, four memories",
           *[box(16 + 79 * k, 46, 71, 40, f"Rank {k}", "teal", 14) + wire(f"M{51.5 + 79 * k} 86V112") + box(16 + 79 * k, 112, 71, 44, "x = 42" if k == 0 else "x = 0", "copper" if k == 0 else "blue", 14) for k in range(4)], mid(170, 184, "&amp;x = 00007FF675A39080 in all four", size=13)),
     panel("Rank 0 sends 42 to rank 1, so x becomes 42 on rank 1 while ranks 2 and 3 still hold 0", 210, "After one message, 0 to 1",
           *[box(16 + 79 * k, 46, 71, 40, f"Rank {k}", "teal", 14) + wire(f"M{51.5 + 79 * k} 86V112") + box(16 + 79 * k, 112, 71, 44, "x = 42" if k < 2 else "x = 0", "copper" if k < 2 else "blue", 14) for k in range(4)],
           wire("M51.5 156V176H130.5V158", COPPER), tip(130.5, 157, 270, COPPER), say(142, 181, "42", True)))

# 7.2 Six functions
save("l07-ch02-comm",
     panel("MPI_COMM_WORLD holds eight processes with ranks 0 to 7", 214, "MPI_COMM_WORLD: 8 processes", box(16, 46, 308, 150, "", "grey"),
           *[box(30 + 74 * (k % 4), 62 + 62 * (k // 4), 58, 48, k, "teal", 18) for k in range(8)]),
     panel("The same eight processes split into two groups: world ranks 4 to 7 have group ranks 0 to 3", 214, "Two smaller communicators",
           *[box(16, 46 + 78 * g, 308, 72, "", "grey") + "".join(box(30 + 74 * k, 56 + 78 * g, 58, 30, k, "copper" if g else "blue", 16) + mid(59 + 74 * k, 107 + 78 * g, f"world {4 * g + k}", size=12) for k in range(4)) for g in range(2)]))
def role(rank, take):
    s = box(60, 46, 220, 34, "MPI_Init", "grey", 14) + wire("M170 80V94") + box(60, 94, 220, 34, f"MPI_Comm_rank gives {rank}", "blue", 14) + wire(f"M170 128V146H{88 if take == 0 else 252}V162") + arrow(88 if take == 0 else 252, 162)
    s += box(20, 162, 136, 38, "manager", "copper" if take == 0 else "grey") + box(184, 162, 136, 38, "worker", "teal" if take else "grey")
    return s + wire(f"M{88 if take == 0 else 252} 200V218H170V232") + box(60, 232, 220, 34, "MPI_Finalize", "grey", 14)
save("l07-ch02-roles", panel("Rank 0 runs the program and takes the manager branch", 282, "Rank 0", role(0, 0)), panel("Rank 2 runs the same program and takes the worker branch", 282, "Rank 2", role(2, 1)))

# 7.3 Send and receive
def args(rows):
    return "".join(box(16, 46 + 38 * k, 104, 32, a, i, 14) + say(130, 67 + 38 * k, t, size=13) for k, (a, i, t) in enumerate(rows))
save("l07-ch03-args",
     panel("The six arguments of MPI_Send: buf, count, datatype, dest, tag, comm", 326, "MPI_Send",
           args([("buf", "blue", "where the data starts"), ("count", "blue", "how many elements"), ("datatype", "blue", "what each element is"), ("dest", "copper", "rank of the receiver"), ("tag", "copper", "your label for it"), ("comm", "copper", "which communicator")])),
     panel("The seven arguments of MPI_Recv: buf, count, datatype, source, tag, comm, status", 326, "MPI_Recv",
           args([("buf", "blue", "where to put the data"), ("count", "blue", "how many fit, at most"), ("datatype", "blue", "what each element is"), ("source", "copper", "rank of the sender"), ("tag", "copper", "the label you want"), ("comm", "copper", "which communicator"), ("status", "teal", "facts about what came")])))
def early(title, alt, wait):
    s = say(16, 74, "Rank 0", True, size=13) + say(16, 124, "Rank 1", True, size=13) + box(70, 104, 200, 32, "asleep", "grey", 14) + box(270, 104, 40, 32, "Recv", "teal", 12)
    s += box(70, 54, 200, 32, "waiting in MPI_Send", "copper", 14) + box(270, 54, 40, 32, "", "blue") if wait else box(70, 54, 5, 32, "", "copper") + box(75, 54, 235, 32, "carries on", "blue", 14)
    return panel(alt, 186, title, s, wire("M70 148H310"), mid(74, 168, "0", size=13), mid(266, 168, "1 second", size=13))
save("l07-ch03-early", early("400 bytes: returns at once", "Rank 0 returns from MPI_Send after 7 microseconds although rank 1 is asleep for a second", False),
     early("4 MB: waits for the receive", "Rank 0 stays in MPI_Send for a second, until rank 1 wakes up and calls MPI_Recv", True))
save("l07-ch03-tags",
     panel("The receive for tag 3 skips the first message and takes the second", 200, "First receive: tag 3", say(16, 58, "messages, in the order sent", size=13),
           box(16, 68, 146, 40, "tag 7: 700", "copper"), box(178, 68, 146, 40, "tag 3: 300", "blue"), line(251, 108, 251, 143), box(178, 144, 146, 40, "wants tag 3", "blue"), say(16, 134, "skipped: it has", size=13), say(16, 152, "another tag", size=13)),
     panel("The receive for tag 7 then takes the first message", 200, "Second receive: tag 7", say(16, 58, "messages, in the order sent", size=13),
           box(16, 68, 146, 40, "tag 7: 700", "copper"), dash("M178 68H324V108H178Z"), mid(251, 93, "taken", size=13), line(89, 108, 89, 143), box(16, 144, 146, 40, "wants tag 7", "copper")))

# 7.4 Wildcards and status
save("l07-ch04-any",
     panel("With a fixed source, rank 0 waits for worker 1 although worker 3 is ready", 234, "source = 1",
           box(105, 48, 130, 40, "Rank 0", "copper"), *[box(20 + 105 * k, 162, 90, 40, f"Rank {k + 1}", "teal" if k == 2 else "grey") for k in range(3)], dash("M65 162L140 90"), wire("M275 162L238 126", TEAL), mid(65, 218, "still working", size=12), mid(275, 218, "ready", size=12), mid(258, 116, "has to wait", size=13)),
     panel("With MPI_ANY_SOURCE, rank 0 takes the message of worker 3, which is ready first", 234, "source = MPI_ANY_SOURCE",
           box(105, 48, 130, 40, "Rank 0", "copper"), *[box(20 + 105 * k, 162, 90, 40, f"Rank {k + 1}", "teal" if k == 2 else "grey") for k in range(3)], line(275, 162, 200, 90, TEAL), mid(65, 218, "still working", size=12), mid(275, 218, "ready", size=12), say(250, 122, "received", size=13)))
save("l07-ch04-room",
     panel("A buffer with room for ten elements receives a message of four elements: six places stay unchanged and MPI_Get_count gives 4", 186, "Room for 10, message of 4",
           *[box(18 + 76 * 0 + 30.4 * k, 52, 28, 30, "", "teal") for k in range(4)], say(146, 72, "message", size=13), *[box(18 + 30.4 * k, 108, 28, 30, "" if k < 4 else "", "teal" if k < 4 else "grey") for k in range(10)], arrow(77, 104), wire("M77 84V104"), mid(170, 164, "fine: MPI_Get_count gives 4")),
     panel("A buffer with room for five elements cannot hold a message of ten elements: this is a truncation error", 186, "Room for 5, message of 10",
           *[box(18 + 30.4 * k, 52, 28, 30, "", "teal" if k < 5 else "copper") for k in range(10)], *[box(18 + 30.4 * k, 108, 28, 30, "", "grey") for k in range(5)], say(182, 128, "5 do not fit", size=13), arrow(92, 104), wire("M92 84V104"), mid(170, 164, "error: MPI_ERR_TRUNCATE")))

# 7.5 Ping-pong
def pong(trips):
    s = say(60, 56, "Rank 0", True, "middle") + say(280, 56, "Rank 1", True, "middle") + wire("M60 66V236M280 66V236", GREY)
    h = 160 / trips
    for k in range(trips):
        y = 72 + h * k
        s += line(60, y, 278, y + h * .42, TEAL) + line(280, y + h * .5, 62, y + h * .92, COPPER)
    return s
save("l07-ch05-pingpong",
     panel("One round trip: rank 0 sends to rank 1, which sends the message back", 262, "One round trip", pong(1), mid(170, 92, "ping"), mid(170, 214, "pong"), say(16, 252, "time runs down", size=13)),
     panel("A batch: many round trips between two readings of the clock", 262, "A batch of round trips", pong(4), say(16, 252, "read the clock before and after all of them", size=13)))

# 7.6 Token ring
ring = lambda k, r=76: (170 + r * math.sin(k * math.pi / 4), 148 - r * math.cos(k * math.pi / 4))
def arcs():
    s = ""
    for k in range(8):
        (x1, y1), (x2, y2) = ring(k), ring(k + 1)
        d = math.hypot(x2 - x1, y2 - y1); u, v = (x2 - x1) / d, (y2 - y1) / d
        s += line(x1 + 18 * u, y1 + 18 * v, x2 - 19 * u, y2 - 19 * v, COPPER if k == 7 else "#aaa69d")
    return s
save("l07-ch06-ring",
     panel("Eight processes in a ring: each sends to the next one, and rank 7 sends to rank 0", 250, "Eight processes in a ring",
           *[f'<circle cx="{ring(k)[0]:.1f}" cy="{ring(k)[1]:.1f}" r="16" fill="#24473f" stroke="#3a9f86"/>' + mid(ring(k)[0], ring(k)[1] + 5, k, True) for k in range(8)], arcs()),
     panel("Neighbours: rank 0 has prev 7 and next 1, rank 3 has prev 2 and next 4, rank 7 has prev 6 and next 0", 250, "Who are my neighbours?",
           mid(64, 62, "prev"), mid(170, 62, "me"), mid(276, 62, "next"),
           *[box(24, 76 + 56 * i, 80, 38, a, "copper" if wa else "grey") + box(130, 76 + 56 * i, 80, 38, b, "teal") + box(236, 76 + 56 * i, 80, 38, c, "copper" if wc else "grey") + line(104, 95 + 56 * i, 128, 95 + 56 * i) + line(210, 95 + 56 * i, 234, 95 + 56 * i) for i, (a, b, c, wa, wc) in enumerate(((7, 0, 1, 1, 0), (2, 3, 4, 0, 0), (6, 7, 0, 0, 1)))]))
Y = lambda k: 52 + 46 * k
save("l07-ch06-versions",
     panel("Version 1 with four processes: every rank sends its own buffer first, but only rank 0 has filled it", 262, "Version 1: all send first",
           *[say(16, Y(k) + 21, f"P{k}", True) + box(48, Y(k), 104, 32, "sends Hello!" if k == 0 else "sends ???", "copper" if k == 0 else "grey", 13) + box(204, Y(k), 120, 32, "gets Hello!" if k == 1 else "gets ???", "copper" if k == 1 else "grey", 13) for k in range(4)],
           *[line(152, Y(k) + 16, 202, Y(k + 1) + 16) for k in range(3)], line(152, Y(3) + 16, 202, Y(0) + 20), say(16, 248, "time runs to the right", size=13)),
     panel("Version 2 with four processes: each rank receives the token before it sends it on, so the work forms a staircase", 262, "Version 2: receive, then send",
           *[say(16, Y(k) + 21, f"P{k}", True) + box(48 + 56 * k, Y(k), 44, 32, "S" if k == 0 else "R S", "copper", 13) for k in range(4)], box(280, Y(0), 44, 32, "R", "copper", 13),
           *[wire(f"M{92 + 56 * k} {Y(k) + 16}H{126 + 56 * k}V{Y(k + 1) - 2}") + arrow(126 + 56 * k, Y(k + 1) - 1) for k in range(3)], wire(f"M260 {Y(3) + 16}H302V{Y(0) + 34}"), tip(302, Y(0) + 33, 270), say(16, 248, "S = send, R = receive", size=13)))
def square(title, alt, label, away, foot):
    P = [(40, 60), (216, 60), (216, 160), (40, 160)]
    s = "".join(box(x, y, 84, 48, "", "copper") + mid(x + 42, y + 20, f"Rank {k}", True, 14) + mid(x + 42, y + 38, label, size=12) for k, (x, y) in enumerate(P))
    seg = [(124, 84, 214, 84), (258, 108, 258, 158), (216, 184, 126, 184), (82, 160, 82, 110)]           # k -> k+1
    for x1, y1, x2, y2 in seg:
        if away: s += line(x1, y1, x2, y2)
        else:                                                                                              # k+1 waits for k
            dx, dy = (x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1)
            s += line(x2 + 2 * dx, y2 + 2 * dy, x1 + 2 * dx, y1 + 2 * dy)
    return panel(alt, 246, title, s, mid(170, 232, foot, size=13))
save("l07-ch06-deadlock",
     square("Everyone receives first", "Each of four ranks waits in MPI_Recv for a message from the rank before it, so none of them ever sends", "in Recv", False, "an arrow means: waits for a send from"),
     square("Everyone sends a large message first", "Each of four ranks waits in MPI_Send until the next rank posts a receive, so none of them ever receives", "in Send", True, "an arrow means: waits for a receive by"))

# 7.7 Sieve
def by(v):
    for k in (2, 3, 5, 7):
        if v % k == 0 and v >= k * k: return k
    return 0
shade = {2: "grey", 3: "teal", 5: "copper", 7: "blue"}
def grid(pick):
    return "".join(box(20 + 30 * ((v - 1) % 10), 46 + 27 * ((v - 1) // 10), 28, 25, v, pick(v), 12) if pick(v) else mid(34 + 30 * ((v - 1) % 10), 63 + 27 * ((v - 1) // 10), v, size=12) for v in range(2, 61))
legend = "".join(box(20 + 76 * i, 216, 14, 14, "", shade[k]) + say(40 + 76 * i, 228, f"k = {k}", size=13) for i, k in enumerate((2, 3, 5, 7)))
save("l07-ch07-trace",
     panel("The numbers 2 to 60, coloured by the value of k that marks them first: 29 by 2, 9 by 3, 3 by 5 and 1 by 7", 246, "Which k marks each number first", grid(lambda v: shade.get(by(v))), legend),
     panel("The 17 numbers that stay unmarked are the primes up to 60", 246, "What is left: 17 primes", grid(lambda v: None if by(v) else "teal"), say(20, 228, "coloured = never marked", size=13)))
B = [(2, 15, "none"), (16, 30, "25"), (31, 45, "35"), (46, 60, "50")]
save("l07-ch07-blocks",
     panel("For k = 5 the first multiple to mark is none in block 2 to 15, 25 in 16 to 30, 35 in 31 to 45 and 50 in 46 to 60", 246, "Marking, k = 5", say(128, 60, "block", size=13), mid(270, 60, "first to mark", size=13),
           *[say(16, 90 + 42 * k, f"Rank {k}") + box(80, 68 + 42 * k, 130, 34, f"{a} to {b}", "teal") + box(236, 68 + 42 * k, 68, 34, f, "copper" if f != "none" else "grey", 14) for k, (a, b, f) in enumerate(B)]),
     panel("Rank 0 finds the next k, 7, and broadcasts it to ranks 1, 2 and 3", 246, "Then the next k", box(70, 48, 200, 44, "Rank 0 finds k = 7", "copper"), box(16, 112, 308, 34, "MPI_Bcast", "blue"), wire("M170 92V111"), arrow(170, 111),
           *[box(16 + 80 * k, 186, 68, 40, f"k = 7", "teal", 14) + line(50 + 80 * k, 146, 50 + 80 * k, 185) for k in range(4)]))

# 7.8 Collectives
def pe(y, texts, inks, size=14):
    return "".join(box(16 + 79 * k, y, 71, 38, t, i, size) for k, (t, i) in enumerate(zip(texts, inks)))
heads = "".join(mid(51.5 + 79 * k, 56, f"rank {k}", size=13) for k in range(4))
save("l07-ch08-three",
     panel("Barrier: ranks arrive at different times and none leaves until the last one has arrived", 216, "MPI_Barrier", heads, *[box(41.5 + 79 * k, 66, 20, h, "", "teal") + dash(f"M{51.5 + 79 * k} {66 + h}V160") for k, h in enumerate((30, 78, 54, 94))], wire("M16 160H324", COPPER), *[line(51.5 + 79 * k, 162, 51.5 + 79 * k, 182) for k in range(4)], mid(170, 204, "all go on together", size=13)),
     panel("Broadcast: rank 0 holds 5, and afterwards all four ranks hold 5", 216, "MPI_Bcast, root 0", heads, pe(66, ("5", "", "", ""), ("copper", "grey", "grey", "grey")), wire("M51.5 104V126H288.5", COPPER), *[line(51.5 + 79 * k, 126, 51.5 + 79 * k, 149, COPPER) for k in range(4)], pe(150, "5555", ["copper"] * 4)),
     panel("Reduce with sum: the ranks hold 4, 10, 16 and 22 and rank 0 receives 52", 216, "MPI_Reduce, MPI_SUM, root 0", heads, pe(66, ("4", "10", "16", "22"), ["teal"] * 4), *[wire(f"M{51.5 + 79 * k} 104V126") for k in range(4)], wire("M288.5 126H51.5"), line(51.5, 126, 51.5, 149), pe(150, ("52", "", "", ""), ("copper", "grey", "grey", "grey"))),
     panel("Reduce with MAXLOC: the pairs are 31 on 0, 87 on 1, 64 on 2 and 87 on 3, and rank 0 receives 87 on 1", 216, "MPI_Reduce, MPI_MAXLOC, root 0", heads, pe(66, ("31, 0", "87, 1", "64, 2", "87, 3"), ["teal"] * 4), *[wire(f"M{51.5 + 79 * k} 104V126") for k in range(4)], wire("M288.5 126H51.5"), line(51.5, 126, 51.5, 149), pe(150, ("87, 1", "", "", ""), ("copper", "grey", "grey", "grey"))))
X8 = lambda k: 34 + 39 * k
def rows(steps, h, name):
    s = "".join(box(X8(k) - 14, 46, 28, 28, k, "copper" if k == 0 else "grey", 13) for k in range(8))
    for i, sends in enumerate(steps):
        y = 74 + h * (i + 1)
        s += "".join(wire(f"M{X8(a)} {y - 7}V{y}H{X8(b) - 2}", TEAL) + tip(X8(b), y, 0, TEAL) for a, b in sends)
    return s
def tree():
    have, s, y = [0], "", 46
    s += "".join(box(X8(k) - 14, y, 28, 28, k, "copper" if k == 0 else "grey", 13) for k in range(8))
    for i, sends in enumerate(([(0, 4)], [(0, 2), (4, 6)], [(0, 1), (2, 3), (4, 5), (6, 7)])):
        y2 = 46 + 56 * (i + 1)
        have += [b for _, b in sends]
        s += "".join(line(X8(a), y2 - 28, X8(b) - 4 if b - a > 1 else X8(b) - 6, y2 - 2, TEAL) for a, b in sends)
        s += "".join(box(X8(k) - 14, y2, 28, 28, k, "copper" if k in have else "grey", 13) for k in range(8))
    return s
save("l07-ch08-tree",
     panel("A loop: rank 0 sends seven times, to ranks 1 to 7 in turn", 278, "Loop: 7 sends, one after another", rows([[(0, b)] for b in range(1, 8)], 24, ""), say(16, 264, "each arrow is one step", size=13)),
     panel("A tree: rank 0 sends to 4, then 0 and 4 send to 2 and 6, then 0, 2, 4 and 6 send to 1, 3, 5 and 7", 278, "Tree: 3 steps", tree(), say(16, 264, "coloured = has the data", size=13)))

# 7.9 Recap
def place(block):
    s = ""
    for h in range(4):
        x, y = 16 + 158 * (h % 2), 46 + 88 * (h // 2)
        s += box(x, y, 150, 80, "", "grey") + say(x + 10, y + 21, f"h{h + 1}", True, size=13)
        s += "".join(box(x + 8 + 34 * c, y + 32, 31, 36, 4 * h + c if block else h + 4 * c, "teal" if h % 2 == 0 else "blue", 13) for c in range(4))
    return s
save("l07-ch09-place",
     panel("Block placement: ranks 0 to 3 on h1, 4 to 7 on h2, 8 to 11 on h3, 12 to 15 on h4", 232, "h1:4,h2:4,h3:4,h4:4", place(True)),
     panel("Round robin: ranks 0, 4, 8, 12 on h1, then 1, 5, 9, 13 on h2, 2, 6, 10, 14 on h3 and 3, 7, 11, 15 on h4", 232, "h1,h2,h3,h4", place(False)))
prod = [2, 2, 6, 4, 10, 6, 14, 8]
save("l07-ch09-dot",
     panel("Each of four ranks owns two products and adds them: 4, 10, 16 and 22", 246, "Each rank adds its own block", *[mid(51.5 + 79 * k, 58, f"rank {k}", size=13) + "".join(box(16 + 79 * k + 36.5 * j, 86, 34.5, 34, prod[2 * k + j], "teal", 14) + mid(33.5 + 79 * k + 36.5 * j, 80, 2 * k + j, size=12) for j in range(2)) + line(51.5 + 79 * k, 120, 51.5 + 79 * k, 159) + box(16 + 79 * k, 160, 71, 38, prod[2 * k] + prod[2 * k + 1], "copper") for k in range(4)], mid(170, 224, "local sums, in four memories", size=13)),
     panel("MPI_Reduce adds the four local sums and leaves 52 on rank 0", 246, "MPI_Reduce combines them", *[mid(51.5 + 79 * k, 58, f"rank {k}", size=13) + box(16 + 79 * k, 68, 71, 38, prod[2 * k] + prod[2 * k + 1], "copper") + wire(f"M{51.5 + 79 * k} 106V130") for k in range(4)], wire("M288.5 130H51.5"), line(51.5, 130, 51.5, 159), box(16, 160, 71, 38, 52, "blue"), say(100, 184, "total, on rank 0 only", size=13)))
