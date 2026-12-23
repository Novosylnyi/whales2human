"""Checks chosen after the score (plan.md).

python3 -I experiments/foreseen-start/after.py DIR    DIR as for score.py. Needs numpy.
"""
import bisect, importlib.util, math, multiprocessing as mp, os, sys

import numpy as np

spec = importlib.util.spec_from_file_location("s", os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)


def classes(by):
    """Starts of every voice, split by whether the caller kept its own last interval."""
    out = {"on time": [], "off": [], "no history": []}
    for v, s in by.items():
        for i, x in enumerate(s):
            p = s[i - 1] - s[i - 2] if i > 1 else 0
            if not S.PMIN <= p <= S.PMAX:
                k = "no history"
            else:
                k = "on time" if abs(x - s[i - 1] - p) <= .25 else "off"
            out[k].append((v, x))
    return out


def pairs(cls):
    """Joint starts by the punctuality of A. Every pair counts once with each whale as A."""
    n = dict.fromkeys(("on time", "off", "no history"), 0)
    for a, b, by in cls:
        for k, xs in classes(by).items():
            for v, x in xs:
                for u, s in by.items():
                    if u != v and "w" in (u, v):
                        n[k] += bisect.bisect_left(s, x + S.NEAR) - bisect.bisect_right(s, x - S.NEAR)
    return n


def slid(cls, us):
    tot = dict.fromkeys(("on time", "off", "no history"), 0.0)
    for u in us:
        for a, b, by in cls:
            # the class comes from the unslid train, so the wrap cannot change it
            for k, xs in classes(by).items():
                for v, x in xs:
                    for w, s in by.items():
                        if w != v and "w" in (w, v):
                            y = a + (x - a + u) % (b - a)
                            tot[k] += (bisect.bisect_left(s, y + S.NEAR) - bisect.bisect_right(s, y - S.NEAR)) / len(us)
    return tot


def null(seed):
    r = np.random.default_rng(seed)
    w = [S.world(r, [c], "none", 0)[0] for c in S.DATA["all"]]
    back = [(-b, -a, {v: [-x for x in reversed(s)] for v, s in by.items()}) for a, b, by in w]
    f, g = S.count(w), S.count(back)
    return [math.log(max(S.crowd(f[k]), .01) / max(S.crowd(g[k]), .01)) for k in ("main", "vacant")]


def punctual(job):
    """One made-up world: crowding in the main set, joint starts over chance with A on time and off."""
    seed, kind, share, sd = job
    w = S.world(np.random.default_rng(seed), S.DATA["all"], kind, share, sd)
    o, e = pairs(w), slid(w, np.concatenate([np.arange(-10, -2, .8), np.arange(2.4, 10, .8)]))
    return S.crowd(S.count(w)["main"]), o["on time"], e["on time"], o["off"], e["off"]


def main(root):
    cls = S.load(root)
    allc = S.DATA["all"] = [c for v in cls.values() for c in v]
    print("1. Other limits, main set (planned: centre .25, beside to .75, empty 1.5, B due .75, active 15)")
    for name, val in (("CENTRE", .15), ("CENTRE", .35), ("VACANT", 1.0), ("VACANT", 2.0), ("DUE", .5), ("DUE", 1.0),
                      ("ACTIVE", 10.), ("ACTIVE", 30.), ("PMAX", 8.), ("PMAX", 20.)):
        old = getattr(S, name)
        setattr(S, name, val)
        t = S.count(allc)["main"]
        w = 2 * S.CENTRE, 2 * (S.SHOULDER - S.CENTRE)
        print(f"   {name} {val}: rounds {t[0]:.0f}, {t[1]:.0f} and {t[2]:.0f}, crowding "
              f"{t[1] / w[0] / (t[2] / w[1]):.2f}")
        setattr(S, name, old)
    print("2. Due time from the mean of A's last two intervals")
    t = S.count(allc, lambda v, i, s: (s[i] - s[i - 2]) / 2 if i > 1 and s[i - 1] - s[i - 2] <= S.PMAX
                else s[i] - s[i - 1])
    print("   " + ", ".join(f"{k} {S.crowd(t[k]):.2f} ({t[k][1]:.0f}/{t[k][2]:.0f})" for k in S.SETS))
    print("3. Starts of B by distance from the due time, main set, quarter seconds from -1.5 to 1.5")
    h = np.zeros(12)
    for c in allc:
        for B, e, vac, due, q in S.rounds(c):
            if vac and not due:
                h += np.histogram([x - e for x in q], bins=12, range=(-1.5, 1.5))[0]
    print("   " + " ".join(f"{x:.0f}" for x in h))
    print("4. Joint starts (within .15 s) by whether A kept its own last interval within .25 s")
    us = np.concatenate([np.arange(-10, -2, .1), np.arange(2.1, 10.01, .1)])
    o, e = pairs(allc), slid(allc, us)
    for k in o:
        print(f"   A {k}: {o[k]} joint, {e[k]:.1f} expected, ratio {o[k] / e[k]:.2f}")
    days, r = list(cls), np.random.default_rng(3)
    per = {d: (pairs(cls[d]), slid(cls[d], us[::4])) for d in days}
    ratio = []
    for _ in range(4000):
        ds = r.choice(days, len(days))
        f = lambda k: sum(per[d][0][k] for d in ds) / max(1e-9, sum(per[d][1][k] for d in ds))
        ratio.append(f("on time") / f("off") if f("off") else math.nan)
    print("   on time over off, dates redrawn: %.2f to %.2f" % tuple(np.nanpercentile(ratio, [2.5, 97.5])))
    print("5. Forward against backward crowding, 1,000 slid worlds")
    back = [(-b, -a, {v: [-x for x in reversed(s)] for v, s in by.items()}) for a, b, by in allc]
    f, g = S.count(allc), S.count(back)
    with mp.Pool(4) as pool:
        ns = np.array(pool.map(null, range(1000), chunksize=10))
    for i, k in enumerate(("main", "vacant")):
        x = math.log(S.crowd(f[k]) / S.crowd(g[k]))
        print(f"   {k}: {S.crowd(f[k]):.2f} forward, {S.crowd(g[k]):.2f} backward, "
              f"one-sided p {(1 + np.sum(ns[:, i] >= x)) / 1001:.3f}")
    print("6. Made-up whales: worlds with crowding no higher than the real one, and check 4 on them (300 worlds)")
    real, seen = S.crowd(f["main"]), o["on time"] / e["on time"] / (o["off"] / e["off"])
    with mp.Pool(4) as pool:
        for kind, share, sd in (("none", 0, .1), ("together", .2, .1), ("foresee", 1, .1), ("foresee", .5, .1),
                                ("foresee", .3, .1), ("foresee", .2, .1), ("foresee", .1, .1), ("foresee", 1, .2),
                                ("foresee", .5, .2), ("foresee", .3, .2), ("foresee", .2, .2), ("foresee", .1, .2)):
            x = np.array(pool.map(punctual, [(i, kind, share, sd) for i in range(300)], chunksize=5))
            r = x[:, 1] / x[:, 2] / (x[:, 3] / x[:, 4])
            print(f"   {kind} {share:.0%}, spread {sd}: crowding as low {np.mean(x[:, 0] <= real):.3f}; on time "
                  f"{x[:, 1].sum() / x[:, 2].sum():.2f}, off {x[:, 3].sum() / x[:, 4].sum():.2f}, on over off "
                  f"{np.median(r):.2f} ({np.percentile(r, 2.5):.2f} to {np.percentile(r, 97.5):.2f}), "
                  f"as low as the real {seen:.2f}: {np.mean(r <= seen):.3f}", flush=True)
    print("7. Does A give way? Then B's starts gather before the due time. All empty rounds, 400 slid worlds")

    def halves(cs):
        n = np.zeros(2)
        for c in cs:
            for B, e, vac, due, q in S.rounds(c):
                if vac:
                    n += np.histogram([x - e for x in q], bins=[-S.CENTRE, 0, S.CENTRE])[0]
        return n
    r = np.random.default_rng(1)
    x, y = halves(allc), np.array([halves(S.world(r, allc, "none", 0)) for _ in range(400)])
    print(f"   {x[0]:.0f} in the quarter second before, {x[1]:.0f} after; slid {y[:, 0].mean():.1f} and "
          f"{y[:, 1].mean():.1f}; as many more before: {np.mean(y[:, 0] - y[:, 1] >= x[0] - x[1]):.3f}")


if __name__ == "__main__":
    main(sys.argv[1])
