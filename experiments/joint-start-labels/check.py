"""Second count of the key rows, plain Python, no code shared with score.py. Chance by 4,000 random shifts per cluster.

python3 -I experiments/joint-start-labels/check.py S19A.csv
"""
import csv
import random
import statistics
import sys

random.seed(11)
by_tag = {}
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    if r["Tag"] == "sw133b" or r["Focal"] == "":
        continue
    clicks = [float(r["TsTo"])]
    for i in range(1, int(float(r["nClicks"]))):
        step = float(r.get(f"ICI{i}") or 0)
        if step <= 0:
            break
        clicks.append(clicks[-1] + step)
    pulses = [float(r[f"IPI{i}"] or 0) for i in range(1, 41)]
    pulses = [x for x in pulses if x > 0]
    mid = statistics.median(pulses) if pulses else 0
    clear = 2.4 <= mid <= 4.5 and statistics.median([abs(x - mid) for x in pulses]) <= .05
    by_tag.setdefault(r["Tag"], []).append((clicks, r["nClicks"], float(r["Focal"]) == 1, mid, clear))

best = {}
for tag in sorted(by_tag):
    k = sum(c[2] for c in by_tag[tag])
    if k > best.get(tag[2:5], ("", 0))[1]:
        best[tag[2:5]] = tag, k


def copy(o, w):
    if any(abs(a - b) <= .001 for a in o[0] for b in w[0]):
        return True
    if o[1] != w[1] or len(o[0]) != len(w[0]) or abs(o[0][0] - w[0][0]) > 2:
        return False
    return all(abs((o[0][i + 1] - o[0][i]) - (w[0][i + 1] - w[0][i])) <= .010 for i in range(len(o[0]) - 1))


def echo(w, o):
    a, b = sorted(([x - c[0][0] for x in c[0]] for c in (w, o)), key=len)
    for p in a:
        for q in b:
            free, hits = list(b), 0
            for x in a:
                m = [y for y in free if abs(y - x - (q - p)) <= .005 + 1e-12]
                if m:
                    free.remove(m[0])
                    hits += 1
            if hits >= 3 and hits >= .75 * len(a) - 1e-9:
                return True
    return False


kinds = ("all", "V", "clear > 0.10 ms", "clear > 0.083 ms")
seen, chance = dict.fromkeys(kinds, 0), dict.fromkeys(kinds, 0.0)
memo = {}


def add(out, w, o, x):
    if id(o) + id(w) * 1j not in memo:
        memo[id(o) + id(w) * 1j] = echo(w, o)
    out["all"] += x
    if memo[id(o) + id(w) * 1j]:
        return
    d = abs(w[3] - o[3])
    out["V"] += x * (d > .042)
    out["clear > 0.10 ms"] += x * (w[4] and o[4] and d > .10)
    out["clear > 0.083 ms"] += x * (w[4] and o[4] and d > .083)


stretches = 0
for tag, _ in best.values():
    own = [c for c in by_tag[tag] if c[2]]
    line = sorted([c for c in by_tag[tag] if c[2] or not any(copy(c, w) for w in own)], key=lambda c: c[0][0])
    parts, last = [], -1e9
    for c in line:
        if c[0][0] > last + 30:
            parts.append([])
            last = -1e9
        parts[-1].append(c)
        last = max(last, c[0][-1])
    for p in parts:
        W, O = [c for c in p if c[2]], [c for c in p if not c[2]]
        lo, hi = p[0][0][0], max(c[0][-1] for c in p)
        if len(W) < 2 or len(O) < 2 or hi - lo < 25:
            continue
        stretches += 1
        for o in O:
            for w in W:
                if abs(o[0][0] - w[0][0]) < .15:
                    add(seen, w, o, 1)
        for _ in range(4000):
            u = random.choice((-1, 1)) * random.uniform(2, 10)
            for o in O:
                at = lo + (o[0][0] - lo + u) % (hi - lo)
                for w in W:
                    if abs(at - w[0][0]) < .15:
                        add(chance, w, o, 1 / 4000)
print(stretches, "stretches")
for k in kinds:
    print(f"{k:18} {seen[k]:4} / {chance[k]:.1f} = {seen[k] / chance[k]:.2f}")
