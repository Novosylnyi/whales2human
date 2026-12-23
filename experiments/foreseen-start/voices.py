"""Chosen after the score: joint starts on and off the caller's beat, only where the two voices clearly differ.
A coda listed twice would sit on and off the beat alike and could hide foreseeing.

python3 -I experiments/foreseen-start/voices.py S19A.csv    needs numpy, uses joint-start-labels/score.py
"""
import importlib.util
import pathlib
import sys
from collections import defaultdict

import numpy as np

here = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("labels", here.parent / "joint-start-labels" / "score.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

clusters = L.select(L.load(sys.argv[1]))
seen, slid = L.pairs_of(clusters)
judge = L.Judge(0.0331, 0.042)


def clear(r):
    """As in joint-start-labels/after.py."""
    x = r["ipis"][r["ipis"] > 0]
    return 2.4 <= r["ipi"] <= 4.5 and np.median(abs(x - r["ipi"])) <= 0.05


beat = {}
for tag, own, others, *_ in clusters:
    voices = defaultdict(list)
    for r in own + others:
        voices[r["focal"], r["whale"] if not r["focal"] else ""].append(r)
    for v in voices.values():
        v.sort(key=lambda r: r["start"])
        for i, r in enumerate(v):
            p = v[i - 1]["start"] - v[i - 2]["start"] if i > 1 else 0
            beat[r["line"]] = "none" if not 2 <= p <= 12 else \
                "on" if abs(r["start"] - v[i - 1]["start"] - p) <= .25 else "off"

KEEP = {
    "all pairs": lambda w, o: True,
    "not echo-like": lambda w, o: not judge.echo(w, o),
    "voices more than 0.042 ms apart, not echo-like":
        lambda w, o: abs(w["ipi"] - o["ipi"]) > .042 and not judge.echo(w, o),
    "clear voices more than 0.10 ms apart, not echo-like":
        lambda w, o: clear(w) and clear(o) and abs(w["ipi"] - o["ipi"]) > .10 and not judge.echo(w, o),
}
dates = sorted({c[0] for c in clusters})
rng = np.random.default_rng(8)
draws = rng.integers(0, len(dates), (4000, len(dates)))
for name, keep in KEEP.items():
    t = {k: np.zeros((2, len(dates))) for k in ("on", "off", "none")}
    for j, (src, x) in enumerate(((seen, 1), (slid, 1 / len(L.SHIFTS)))):
        for c, w, o, _ in src:
            if keep(w, o):
                for r in (w, o):
                    t[beat[r["line"]]][j, dates.index(clusters[c][0])] += x
    f = lambda k, d=slice(None): t[k][0][d].sum(-1) / t[k][1][d].sum(-1)
    with np.errstate(all="ignore"):
        q = np.nanpercentile(f("on", draws) / f("off", draws), [2.5, 97.5])
    print(f"{name}: " + ", ".join(f"{k} {t[k][0].sum():.0f} / {t[k][1].sum():.1f} = {f(k):.2f}" for k in t)
          + f"; on over off {f('on') / f('off'):.2f} ({q[0]:.2f} to {q[1]:.2f})")
