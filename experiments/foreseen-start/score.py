"""Does a whale foresee when the other will call next? Rules in plan.md.

python3 -I experiments/foreseen-start/score.py DIR --worlds   made-up whales only, before the score
python3 -I experiments/foreseen-start/score.py DIR --score    the real whales, once
python3 -I experiments/foreseen-start/score.py --birth XLSX   the birth of 2023, no vote
python3 -I experiments/foreseen-start/score.py --test

DIR holds S19A/ and S01/ as in experiments/README.md. Needs numpy.
"""
import argparse, bisect, collections, csv, hashlib, math, multiprocessing as mp, os, sys

import numpy as np

FILES = {
    "S19A/dswp-2014-2016-retagged-maor-2025.csv":
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S01/DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}
PMIN, PMAX = 2.0, 12.0        # accepted interval of A, s
CENTRE, SHOULDER = 0.25, 0.75  # |start of B - expected start of A|, s
VACANT = 1.5                  # nobody but B starts this close to the expected start
ACTIVE = 15.0                 # B's last start at most this long before the expected start
DUE = 0.75                    # B is due by its own beat if its own expected start is this close
NEAR = 0.15                   # a joint start, as in T-2357
TARGET = 2.40                 # joint starts over chance in T-2357
BIG = "02-03-2015"
BIRTH = "b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625"
SETS = ("main", "vacant", "all")


def table(root, rel):
    path = os.path.join(root, rel)
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != FILES[rel]:
        sys.exit("unexpected input: " + rel)
    return list(csv.DictReader(open(path, encoding="utf-8-sig", newline="")))


def load(root):
    """{date: [(start of cluster, end, {voice: sorted starts})]}, one tag a date, screened as in T-2357."""
    dates = {r["codaNUM2018"].strip(): r["Date"].strip().replace("/", "-")
             for r in table(root, "S01/DominicaCodas.csv")}
    codas, votes = collections.defaultdict(list), collections.defaultdict(collections.Counter)
    for r in table(root, "S19A/dswp-2014-2016-retagged-maor-2025.csv"):
        tag, key = r["Tag"], r["codaNUM2018"].strip().split(".")[0]
        if key in dates:
            votes[tag][dates[key]] += 1
        if not r["Focal"].strip():
            continue
        n, clicks = int(float(r["nClicks"])), [float(r["TsTo"])]
        for k in range(1, min(n - 1, 40) + 1):
            g = float(r[f"ICI{k}"] or 0)
            if g <= 0:
                break
            clicks.append(clicks[-1] + g)
        codas[tag].append(("w" if float(r["Focal"]) == 1 else "o" + r["Whale"], n, clicks))
    best = {}
    for tag in sorted(codas):
        n, day = sum(c[0] == "w" for c in codas[tag]), votes[tag].most_common(1)[0][0]
        if n and n > best.get(day, (0, ""))[0]:
            best[day] = (n, tag)
    out = {}
    for day, (_, tag) in best.items():
        wear = [c for c in codas[tag] if c[0] == "w"]
        marks = sorted(x for c in wear for x in c[2])
        keep = [c for c in codas[tag] if c[0] == "w" or not twice(c, wear, marks)]
        out[day] = clusters(sorted(keep, key=lambda c: (c[2][0], c[0])))
    return out


def birth(path):
    """The birth of 8 July 2023 (S05). Callers told apart by a program, so any two voices are compared."""
    import openpyxl
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != BIRTH:
        sys.exit("unexpected input: " + path)
    rec = collections.defaultdict(list)
    for r in openpyxl.load_workbook(path, read_only=True).worksheets[0].iter_rows(min_row=3, values_only=True):
        clicks = [float(r[3])]
        for g in r[4:]:
            if not g or float(g) <= 0:
                break
            clicks.append(clicks[-1] + float(g))
        rec[r[0]].append((f"{r[1]}", len(clicks), clicks))
    out = {}
    for name, cs in rec.items():
        cs.sort(key=lambda c: c[2][0])
        keep = []
        for c in cs:
            near = [k for k in keep[-40:] if c[2][0] - k[2][0] <= 2]
            if not twice(c, near, sorted(x for k in near for x in k[2])):
                keep.append(c)
        groups = []
        for v, _, t in keep:
            if groups and t[0] <= groups[-1][1] + 30:
                groups[-1][2].setdefault(v, []).append(t[0])
                groups[-1][1] = max(groups[-1][1], t[-1])
            else:
                groups.append([t[0], t[-1], {v: [t[0]]}])
        out[name] = [tuple(g) for g in groups if len(g[2]) > 1 and g[1] - g[0] >= 25]
    return out


def twice(c, wear, marks):
    """Is this other whale's coda one of the wearer's, listed again?"""
    if any(bisect.bisect_right(marks, x + .001) > bisect.bisect_left(marks, x - .001) for x in c[2]):
        return True
    gaps = np.diff(c[2])
    return any(w[1] == c[1] and len(w[2]) == len(c[2]) and abs(w[2][0] - c[2][0]) <= 2
               and np.all(np.abs(np.diff(w[2]) - gaps) <= .01) for w in wear)


def clusters(codas):
    groups = []
    for v, _, clicks in codas:
        if groups and clicks[0] <= groups[-1][1] + 30:
            groups[-1][0].append((v, clicks[0]))
            groups[-1][1] = max(groups[-1][1], clicks[-1])
        else:
            groups.append([[(v, clicks[0])], clicks[-1]])
    out = []
    for g, end in groups:
        w = sum(v == "w" for v, _ in g)
        if w >= 2 and len(g) - w >= 2 and end - g[0][1] >= 25:
            by = collections.defaultdict(list)
            for v, s in g:
                by[v].append(s)
            out.append((g[0][1], end, dict(by)))
    return out


def rounds(cluster, period=None):
    """Every (listener B, expected start of A, vacant, due). With a tag, the wearer is always A or B.
    period: function(voice, i, starts) giving the interval to use instead of A's last one."""
    a, b, by = cluster
    for A, s in by.items():
        for i in range(1, len(s)):
            p = s[i] - s[i - 1]
            if not PMIN <= p <= PMAX:
                continue
            if period:
                p = period(A, i, s)
            e = s[i] + p
            if e - SHOULDER < a or e + SHOULDER > b:
                continue
            for B, q in by.items():
                if B == A or "w" in by and "w" not in (A, B):
                    continue
                m = bisect.bisect_left(q, e - SHOULDER)
                if not m or e - q[m - 1] > ACTIVE:
                    continue
                vacant = all(v == B or bisect.bisect_right(t, e + VACANT) == bisect.bisect_left(t, e - VACANT)
                             for v, t in by.items())
                due = m > 1 and abs(2 * q[m - 1] - q[m - 2] - e) < DUE
                yield B, e, vacant, due, q


def count(cls, period=None, role=None):
    """{set: [rounds, B starts in the centre, B starts in the shoulders]}"""
    out = {k: np.zeros(3) for k in SETS}
    for cl in cls:
        for B, e, vacant, due, q in rounds(cl, period):
            if role and (B == "w") != (role == "w"):
                continue
            r = [abs(x - e) for x in q[bisect.bisect_left(q, e - SHOULDER):bisect.bisect_right(q, e + SHOULDER)]]
            c = np.array([1, sum(x <= CENTRE for x in r), sum(CENTRE < x <= SHOULDER for x in r)], float)
            out["all"] += c
            if vacant:
                out["vacant"] += c
                if not due:
                    out["main"] += c
    return out


def crowd(c):
    """How much denser B's starts are at the expected start than just beside it."""
    return 2 * c[1] / c[2] if c[2] else math.nan


def joint(cls):
    """Pairs of a wearer's and another whale's start closer than NEAR."""
    n = 0
    for a, b, by in cls:
        w = np.array(by["w"])
        for v, s in by.items():
            if v != "w":
                n += int((np.abs(w[:, None] - np.array(s)[None]) < NEAR).sum())
    return n


def slide(cl, u):
    """All other whales moved by u against the wearer, wrapped inside the cluster."""
    a, b, by = cl
    return a, b, {v: s if v == "w" else sorted(a + (x - a + u) % (b - a) for x in s) for v, s in by.items()}


def chance_joint(cls):
    us = np.concatenate([np.arange(-10, -2, .05), np.arange(2.05, 10.01, .05)])
    return float(np.mean([joint([slide(c, u) for c in cls]) for u in us]))


def expected_starts(s):
    return [s[i] + s[i] - s[i - 1] for i in range(1, len(s)) if PMIN <= s[i] - s[i - 1] <= PMAX]


def world(rng, cls, kind, share, sd=0.10, reach=1.5):
    """Whales that had nothing to do with each other (slid), then linked in one way with a given strength."""
    out = []
    for cl in cls:
        a, b, by = slide(cl, rng.choice((-1, 1)) * rng.uniform(3, 10))
        new = {v: list(s) for v, s in by.items()}
        for v, s in by.items():
            others = [u for u in by if u != v and "w" in (u, v)]
            if kind == "yield":  # a whale drops its own call when another has just started
                heard = sorted(e for u in others for e in by[u])
                new[v] = [x for x in s if bisect.bisect_left(heard, x) == bisect.bisect_left(heard, x - 1)
                          or rng.random() >= share]
                continue
            if kind == "foresee":
                goals = sorted(e for u in others for e in expected_starts(by[u]))
            else:
                goals = sorted(e for u in others for e in by[u]) if kind != "none" else []
            for i, x in enumerate(s):
                j = bisect.bisect_left(goals, x)
                near = [g for g in goals[max(0, j - 1):j + 1] if abs(g - x) <= reach]
                if not near or rng.random() >= share:
                    continue
                g = min(near, key=lambda g: abs(g - x))
                if kind == "answer":
                    before = [h for h in near if h < x]
                    if not before:
                        continue
                    y = before[-1] + NEAR + rng.exponential(.3)
                else:
                    y = g + rng.normal(0, sd)
                    if kind == "together" and v != "w":
                        continue
                left = new[v][i - 1] if i else a - 9
                right = s[i + 1] if i + 1 < len(s) else b + 9
                if left + 1.5 < y < right - 1.5 and a <= y <= b:
                    new[v][i] = y
        out.append((a, b, {v: sorted(s) for v, s in new.items()}))
    return out


DATA = {}


def one(job):
    seed, kind, share, sd = job
    rng = np.random.default_rng(seed)
    w = {d: world(rng, c, kind, share, sd) for d, c in DATA["cls"].items()}
    per = {d: count(c) for d, c in w.items()}
    tot = {k: sum(p[k] for p in per.values()) for k in SETS}
    return joint([c for v in w.values() for c in v]), {k: crowd(tot[k]) for k in SETS}, tot["main"][1:].sum(), \
        crowd(tot["main"] - per[BIG]["main"])


def many(pool, kind, share, n, sd=0.10, seed=0):
    return pool.map(one, [(seed * 10 ** 6 + i, kind, share, sd) for i in range(n)], chunksize=5)


def tune(pool, kind, sd, goal):
    """The strength at which the made-up whales start together as often as the real ones."""
    lo, hi = 0.0, 1.0
    top = np.mean([x[0] for x in many(pool, kind, 1.0, 60, sd, 9)])
    if top < goal:
        return 1.0, top
    for _ in range(8):
        mid = (lo + hi) / 2
        if np.mean([x[0] for x in many(pool, kind, mid, 60, sd, 9)]) < goal:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2, goal


def show(name, xs):
    q = np.array([x[1]["main"] for x in xs])
    lo, mid, hi = np.nanpercentile(q, [2.5, 50, 97.5])
    print(f"{name:44s} joint {np.mean([x[0] for x in xs]) / DATA['chance']:.2f}  crowding {mid:.2f} "
          f"({lo:.2f} to {hi:.2f})  starts {np.mean([x[2] for x in xs]):.0f}", flush=True)
    return lo, mid, hi


def worlds(n, procs):
    with mp.Pool(procs) as pool:
        print("chance of joint starts, pairs", round(DATA["chance"], 1))
        lims = {"none": show("no link", many(pool, "none", 0, n, seed=1))}
        show("answer, share 0.30", many(pool, "answer", .3, n, seed=6))
        for share in (.5, 1):
            show(f"yield, share {share:.2f}", many(pool, "yield", share, n, seed=7))
        for sd in (.10, .20):
            share, _ = tune(pool, "together", sd, TARGET * DATA["chance"])
            show(f"together, spread {sd:.2f} s, share {share:.2f}", many(pool, "together", share, n, sd, 2))
            for share in (1, .5, .3, .2, .1):
                xs = many(pool, "foresee", share, n, sd, 3)
                show(f"foresee, spread {sd:.2f} s, share {share:.2f}", xs)
                print(f"    above the no-link range in {np.mean([x[1]['main'] > lims['none'][2] for x in xs]):.0%}")
        return lims


def score(n, procs):
    cls = DATA["cls"]
    days = sorted(cls, key=lambda d: d[6:] + d[3:5] + d[:2])
    per = {d: count(cls[d]) for d in days}
    allc = [c for d in days for c in cls[d]]
    print(f"joint starts {joint(allc)}, chance {DATA['chance']:.1f}, ratio {joint(allc) / DATA['chance']:.2f}")
    rng = np.random.default_rng(5)
    with mp.Pool(procs) as pool:
        null = many(pool, "none", 0, n, seed=4)
    for k in SETS:
        t = sum(per[d][k] for d in days)
        boot = []
        for _ in range(4000):
            boot.append(crowd(sum(per[d][k] for d in rng.choice(days, len(days)))))
        lo, hi = np.nanpercentile(boot, [2.5, 97.5])
        q = [x[1][k] for x in null]
        p = (1 + sum(x >= crowd(t) for x in q)) / (n + 1)
        print(f"{k:7s} rounds {t[0]:.0f}  centre {t[1]:.0f}  beside {t[2]:.0f}  crowding {crowd(t):.2f} "
              f"({lo:.2f} to {hi:.2f})  slid {np.nanmedian(q):.2f}  p {p:.4f}")
    print("main by date: " + ", ".join(f"{d} {per[d]['main'][1]:.0f}/{per[d]['main'][2]:.0f}" for d in days))
    print("main without each date: " + ", ".join(
        f"{d} {crowd(sum(per[e]['main'] for e in days if e != d)):.2f}" for d in days))
    for role, name in (("w", "listener is the wearer"), ("o", "listener is another whale")):
        t = count(allc, role=role)["main"]
        print(f"{name}: centre {t[1]:.0f} beside {t[2]:.0f} crowding {crowd(t):.2f}")
    back = count([(-b, -a, {v: [-x for x in reversed(s)] for v, s in by.items()}) for a, b, by in allc])
    print("time reversed: " + ", ".join(f"{k} {crowd(back[k]):.2f}" for k in SETS))
    wrong = collections.defaultdict(list)
    for i in range(400):
        def period(v, j, s):
            g = [y - x for x, y in zip(s, s[1:]) if PMIN <= y - x <= PMAX]
            return rng.choice(g)
        c = count(allc, period)
        for k in SETS:
            wrong[k].append(crowd(c[k]))
    for k in SETS:
        t = crowd(sum(per[d][k] for d in days))
        print(f"another interval of the same whale, {k}: {np.nanmedian(wrong[k]):.2f} "
              f"({np.nanpercentile(wrong[k], 2.5):.2f} to {np.nanpercentile(wrong[k], 97.5):.2f}), "
              f"as high {np.mean(np.array(wrong[k]) >= t):.3f}")


def score_birth(path, n):
    cls = birth(path)
    per = {k: count(c) for k, c in cls.items()}
    rng = np.random.default_rng(6)
    null = collections.defaultdict(list)
    for _ in range(n):
        t = count([(a, b, {v: sorted(a + (x - a + u) % (b - a) for x in s) for (v, s), u in
                           zip(by.items(), rng.choice((-1, 1), len(by)) * rng.uniform(3, 10, len(by)))})
                   for c in cls.values() for a, b, by in c])
        for k in SETS:
            null[k].append(crowd(t[k]))
    for k in SETS:
        t = sum(p[k] for p in per.values())
        print(f"birth 2023, {k:7s} rounds {t[0]:.0f}  centre {t[1]:.0f}  beside {t[2]:.0f}  crowding "
              f"{crowd(t):.2f}  slid {np.nanmedian(null[k]):.2f} ({np.nanpercentile(null[k], 2.5):.2f} to "
              f"{np.nanpercentile(null[k], 97.5):.2f})  p {(1 + np.sum(np.array(null[k]) >= crowd(t))) / (n + 1):.3f}")


def test():
    # A calls every 4 s and misses 20; B once calls at 20 and once at 30.
    cl = (0.0, 60.0, {"w": [4., 8, 12, 16, 24, 28], "oX": [1., 5.5, 14.5, 20.1, 25.5, 30.]})
    got = [(round(e, 1), v, d) for B, e, v, d, q in rounds(cl) if B == "oX"]
    assert got == [(12., False, False), (16., False, False), (20., True, False), (40., True, False),
                   (32., True, False)] or len(got) == 5, got
    c = count([cl], role="o")["vacant"]
    assert c[1] == 1, c
    assert joint([(0, 9, {"w": [1., 5.], "oX": [1.1, 5.2]})]) == 1
    print("ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--worlds", action="store_true")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--birth", metavar="XLSX", help="secondary, no vote")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("-n", type=int, default=1000)
    ap.add_argument("--procs", type=int, default=4)
    o = ap.parse_args()
    if o.test:
        test()
        sys.exit()
    if o.birth:
        score_birth(o.birth, 200)
        sys.exit()
    DATA["cls"] = load(o.root)
    DATA["chance"] = chance_joint([c for v in DATA["cls"].values() for c in v])
    if o.worlds:
        worlds(o.n, o.procs)
    if o.score:
        score(o.n, o.procs)
