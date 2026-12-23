"""Second count of foreseen-start, written from the text of plan.md. Shares no code with score.py.

python3 -I experiments/foreseen-start/check.py DIR    standard library only

It reads, screens, groups and counts in its own way.
"""
import csv, os, random, sys
from collections import Counter


def read(folder, name):
    with open(os.path.join(folder, name), encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.DictReader(f)]


def main(root):
    day_of = {}
    for r in read(root, "S01/DominicaCodas.csv"):
        day_of[r["codaNUM2018"].strip()] = "-".join(reversed(r["Date"].strip().replace("/", "-").split("-")))
    rows = {}
    days = {}
    for r in read(root, "S19A/dswp-2014-2016-retagged-maor-2025.csv"):
        t = r["Tag"]
        d = day_of.get(r["codaNUM2018"].strip().split(".")[0])
        if d:
            days.setdefault(t, Counter())[d] += 1
        if r["Focal"].strip() == "":
            continue
        n = int(float(r["nClicks"]))
        gaps = []
        for k in range(1, 41):
            if k > n - 1:
                break
            x = r["ICI%d" % k]
            if x == "" or float(x) <= 0:
                break
            gaps.append(float(x))
        who = "wearer" if float(r["Focal"]) == 1 else "other " + r["Whale"]
        rows.setdefault(t, []).append(dict(who=who, n=n, t=float(r["TsTo"]), gaps=gaps))
    chosen = {}
    for t, cs in rows.items():
        k = sum(c["who"] == "wearer" for c in cs)
        d = max(sorted(days[t]), key=lambda x: days[t][x])
        if k and (d not in chosen or (-k, t) < chosen[d]):
            chosen[d] = (-k, t)
    stretches = []
    for d in sorted(chosen):
        cs = rows[chosen[d][1]]
        wear = [c for c in cs if c["who"] == "wearer"]
        wclicks = set()
        for c in wear:
            x = c["t"]
            for g in [0] + c["gaps"]:
                x += g
                wclicks.add(round(x * 1e6))
        ordered = sorted(wclicks)
        kept = []
        for c in cs:
            if c["who"] != "wearer":
                x, clash = c["t"], False
                for g in [0] + c["gaps"]:
                    x += g
                    lo, hi = 0, len(ordered)
                    while lo < hi:
                        m = (lo + hi) // 2
                        if ordered[m] < x * 1e6 - 1000:
                            lo = m + 1
                        else:
                            hi = m
                    clash |= lo < len(ordered) and ordered[lo] <= x * 1e6 + 1000
                for w in wear:
                    if w["n"] == c["n"] and len(w["gaps"]) == len(c["gaps"]) and abs(w["t"] - c["t"]) <= 2:
                        clash |= max([abs(a - b) for a, b in zip(w["gaps"], c["gaps"])] or [0]) <= .01
                if clash:
                    continue
            kept.append((c["t"], c["t"] + sum(c["gaps"]), c["who"]))
        kept.sort()
        run, end = [], None
        for c in kept + [(1e12, 1e12, None)]:
            if run and c[0] > end + 30:
                w = sum(x[2] == "wearer" for x in run)
                if w > 1 and len(run) - w > 1 and end - run[0][0] >= 25:
                    stretches.append((d, run[0][0], end, [(x[0], x[2]) for x in run]))
                run, end = [], None
            run.append(c)
            end = c[1] if end is None else max(end, c[1])
    joint = sum(1 for _, _, _, cs in stretches for a in cs if a[1] == "wearer" for b in cs
                if b[1] != "wearer" and abs(a[0] - b[0]) < .15)
    print(len(chosen), "dates,", len(stretches), "stretches,", joint, "joint starts")

    def tally(st):
        d, lo, hi, cs = st
        res = [[0, 0, 0] for _ in range(3)]
        cs = sorted(cs)
        own = {}
        for t, w in cs:
            own.setdefault(w, []).append(t)
        for A in own:
            for x, y in zip(own[A], own[A][1:]):
                if not 2 <= y - x <= 12:
                    continue
                due = 2 * y - x
                if due - .75 < lo or due + .75 > hi:
                    continue
                for B in own:
                    if B == A or (A != "wearer" and B != "wearer"):
                        continue
                    past = [t for t in own[B] if t < due - .75]
                    if not past or due - past[-1] > 15:
                        continue
                    centre = sum(abs(t - due) <= .25 for t in own[B])
                    beside = sum(.25 < abs(t - due) <= .75 for t in own[B])
                    empty = not any(w != B and abs(t - due) <= 1.5 for t, w in cs)
                    bdue = len(past) > 1 and abs(past[-1] + past[-1] - past[-2] - due) < .75
                    for i, ok in enumerate((empty and not bdue, empty, True)):
                        if ok:
                            res[i][0] += 1
                            res[i][1] += centre
                            res[i][2] += beside
        return res

    def total(sts):
        out = [[0, 0, 0] for _ in range(3)]
        for s in sts:
            for a, b in zip(out, tally(s)):
                for i in range(3):
                    a[i] += b[i]
        return out

    real = total(stretches)
    ratio = lambda r: 2 * r[1] / r[2] if r[2] else float("nan")
    for name, r in zip(("main", "vacant", "all"), real):
        print("%-7s rounds %d centre %d beside %d crowding %.2f" % (name, *r, ratio(r)))
    rng, high, seen = random.Random(1), [0, 0, 0], [[], [], []]
    for _ in range(1000):
        moved = []
        for d, lo, hi, cs in stretches:
            u = rng.choice((-1, 1)) * rng.uniform(3, 10)
            moved.append((d, lo, hi, [(t if w == "wearer" else lo + (t - lo + u) % (hi - lo), w) for t, w in cs]))
        for i, r in enumerate(total(moved)):
            seen[i].append(ratio(r))
            high[i] += ratio(r) >= ratio(real[i])
    for i, name in enumerate(("main", "vacant", "all")):
        s = sorted(seen[i])
        print("%-7s slid %.2f (%.2f to %.2f), p %.3f" % (name, s[500], s[25], s[974], (high[i] + 1) / 1001))


if __name__ == "__main__":
    main(sys.argv[1])
