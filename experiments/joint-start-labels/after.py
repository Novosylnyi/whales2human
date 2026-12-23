"""Looks chosen after the score of plan.md.

python3 -I experiments/joint-start-labels/after.py S19A.csv
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)

rows = s.load(sys.argv[1])
clusters = s.select(rows)
seen, slid = s.pairs_of(clusters)
W = 1 / len(s.SHIFTS)
judge = s.Judge(0.0331, 0.042)


def closest(w, o, lag):
    return abs(o["rel"][:, None] + lag - w["rel"][None, :]).min()


def ratio(name, keep):
    dates = sorted({c[0] for c in clusters})
    out = []
    for src, x in ((seen, 1), (slid, W)):
        v = np.zeros(len(dates))
        for c, w, o, lag in src:
            if keep(w, o, lag):
                v[dates.index(clusters[c][0])] += x
        out.append(v)
    a, b = out
    lo, hi = s.redraw(a, b)
    m = np.array([d != "sw061b" for d in dates])
    print(f"{name:44} {a.sum():4.0f} / {b.sum():6.2f} = {a.sum() / b.sum():.2f} ({lo:.2f} to {hi:.2f})"
          f"   without sw061b {a[m].sum():.0f} / {b[m].sum():.2f}")


print("How far apart are two codas of one wearer in pulse interval (next own coda, within 10 s)?")
d = []
for tag, own, *_ in clusters:
    d += [abs(a["ipi"] - b["ipi"]) for a, b in zip(own, own[1:]) if b["start"] - a["start"] < 10]
print("  n", len(d), "quantiles 50, 90, 95, 97.5%:", np.round(np.nanquantile(d, [.5, .9, .95, .975]), 3))
d = [abs(w["ipi"] - o["ipi"]) for _, w, o, _ in seen]
e = [abs(w["ipi"] - o["ipi"]) for _, w, o, _ in slid]
print("  real near pairs, quartiles", np.round(np.nanquantile(d, [.25, .5, .75]), 3),
      " shifted", np.round(np.nanquantile(e, [.25, .5, .75]), 3))

print("\nNear pairs by difference in pulse interval, echo-like ones included")
edges = [0, .025, .05, .1, .2, .4, 9]
for a, b in zip(edges, edges[1:]):
    ratio(f"  {a} to {b} ms", lambda w, o, l: a <= abs(w["ipi"] - o["ipi"]) < b)
ratio("  0 to 0.05 ms, not echo-like", lambda w, o, l: abs(w["ipi"] - o["ipi"]) < .05 and not judge.echo(w, o))

print("\nNear pairs by the closest two clicks of the two codas")
edges = [0, .001, .005, .010, .020, .0331, .06, 9]
for a, b in zip(edges, edges[1:]):
    ratio(f"  {a * 1000:.0f} to {b * 1000:.0f} ms", lambda w, o, l: a <= closest(w, o, l) < b)
ratio("  all, shifted pairs under 1 ms left out", lambda w, o, l: closest(w, o, l) > .001)
ratio("  10 to 33 ms, not echo-like", lambda w, o, l: .010 <= closest(w, o, l) < .0331 and not judge.echo(w, o))

print("\nSame number of clicks or not")
ratio("  same", lambda w, o, l: w["n"] == o["n"])
ratio("  different", lambda w, o, l: w["n"] != o["n"])



def clear(r):
    """A pulse interval one can lean on: 2.4 to 4.5 ms, and half of the clicks within 0.05 ms of the median."""
    x = r["ipis"][r["ipis"] > 0]
    return 2.4 <= r["ipi"] <= 4.5 and np.median(abs(x - r["ipi"])) <= 0.05


def apart(w, o, t):
    return clear(w) and clear(o) and abs(w["ipi"] - o["ipi"]) > t


print("\nThe table holds impossible pulse intervals. Only clear ones on both sides, echo-like pairs never")
bad = sum(not clear(o) for _, _, o, _ in seen)
print(f"  {bad} of 116 pairs have no clear interval for the other voice")
own = [r for r in rows if r["focal"] and len(r["rel"]) >= 6]
rng = np.random.default_rng(2)
planted = [s.deal(own[i], rng) for i in rng.integers(0, len(own), 2000)]
fake = np.array([abs(a["ipi"] - b["ipi"]) for a, b in planted])
print("  planted splits whose halves differ by more than 0.042, 0.083, 0.10 ms:", *(f"{np.mean(fake > t):.3f}" for t in (.042, .083, .10)))
for t in (.042, .083, .10, .15, .237):
    ratio(f"  both clear, more than {t} ms apart", lambda w, o, l: apart(w, o, t) and not judge.echo(w, o))
ratio("  both clear, at most 0.083 ms apart", lambda w, o, l: clear(w) and clear(o) and abs(w["ipi"] - o["ipi"]) <= .083)
ratio("  no clear interval", lambda w, o, l: not (clear(w) and clear(o)))

print("\nPlanted splits certified by a gap limit, and the ratio with that limit")
for g in (.010, .020, .025, .030, .0331):
    x = np.mean([s.judge_plain(a, b, g, 9)[1] for a, b in planted])
    ratio(f"  {g * 1000:.0f} ms, splits certified {x:.3f}", lambda w, o, l: closest(w, o, l) < g and not judge.echo(w, o))

print("\nIs the shortage of tight gaps a sign of splits? The same table for pairs that cannot be splits:")
print("clear intervals more than 0.10 ms apart, not echo-like")
for a, b in ((0, .010), (.010, .0331), (.0331, 9)):
    ratio(f"  {a * 1000:.0f} to {b * 1000:.0f} ms", lambda w, o, l: apart(w, o, .10) and not judge.echo(w, o) and a <= closest(w, o, l) < b)
print("starts 0.15 to 0.5 s apart")
s.NEAR = 0.5
seen, slid = [[p for p in q if abs(p[3]) >= .15] for q in s.pairs_of(clusters)]
for a, b in ((0, .010), (.010, .0331), (.0331, 9)):
    ratio(f"  {a * 1000:.0f} to {b * 1000:.0f} ms", lambda w, o, l: a <= closest(w, o, l) < b)
