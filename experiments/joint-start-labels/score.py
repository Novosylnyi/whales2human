"""Joint starts of S19A: could one whale have made both codas? See plan.md.

python3 -I experiments/joint-start-labels/score.py S19A.csv
"""
import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from statistics import median

import numpy as np

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
NEAR = 0.15
LIMIT = 1.33


def load(path):
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == SHA, "another version of S19A"
    rows = []
    for line, r in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()), 2):
        if r["Tag"] == "sw133b" or r["Focal"] not in ("1.0", "0.0", "1", "0"):
            continue
        gaps = []
        for i in range(1, min(int(float(r["nClicks"])), 41)):
            g = float(r[f"ICI{i}"] or 0)
            if g <= 0:
                break
            gaps.append(g)
        ipi = [float(r[f"IPI{i}"] or 0) for i in range(1, 41)]
        start = float(r["TsTo"])
        rows.append(dict(line=line, tag=r["Tag"], focal=float(r["Focal"]) == 1, whale=r["Whale"],
                         n=int(float(r["nClicks"])), start=start, gaps=np.array(gaps),
                         rel=np.concatenate([[0], np.cumsum(gaps)]),
                         ipis=np.array(ipi), ipi=median([x for x in ipi if x > 0] or [np.nan])))
    return rows


def select(rows):
    wearer = Counter(r["tag"] for r in rows if r["focal"])
    best = {}
    for tag in sorted(wearer):
        day = re.match(r"sw(\d+)", tag)[1]
        if day not in best or wearer[tag] > wearer[best[day]]:
            best[day] = tag
    clusters = []
    for tag in sorted(best.values()):
        mine = [r for r in rows if r["tag"] == tag]
        own = [r for r in mine if r["focal"]]
        clicks = np.sort(np.concatenate([r["start"] + r["rel"] for r in own]))

        def copied(r):
            t = r["start"] + r["rel"]
            i = np.clip(np.searchsorted(clicks, t), 1, len(clicks) - 1)
            if np.minimum(abs(t - clicks[i - 1]), abs(t - clicks[i])).min() <= 0.001:
                return True
            return any(o["n"] == r["n"] and len(o["gaps"]) == len(r["gaps"])
                       and abs(o["start"] - r["start"]) <= 2
                       and (abs(o["gaps"] - r["gaps"]) <= 0.010).all() for o in own)

        keep = sorted((r for r in mine if r["focal"] or not copied(r)), key=lambda r: r["start"])
        group, end = [], -1e9
        groups = []
        for r in keep:
            if r["start"] > end + 30 and group:
                groups.append(group)
                group = []
                end = -1e9
            group.append(r)
            end = max(end, r["start"] + r["rel"][-1])
        groups.append(group)
        for g in groups:
            w = [r for r in g if r["focal"]]
            o = [r for r in g if not r["focal"]]
            lo, hi = g[0]["start"], max(r["start"] + r["rel"][-1] for r in g)
            if len(w) >= 2 and len(o) >= 2 and hi - lo >= 25:
                clusters.append((tag, w, o, lo, hi - lo))
    return clusters


def echo_like(a, b, tol, share):
    """One offset lays most clicks of the shorter coda on clicks of the other."""
    if len(a) > len(b):
        a, b = b, a
    need = max(3, int(np.ceil(share * len(a) - 1e-9)))
    if len(a) < need:
        return False
    for d in (b[:, None] - a[None, :]).ravel():
        i = j = hit = 0
        while i < len(a) and j < len(b):
            x = b[j] - a[i] - d
            if abs(x) <= tol + 1e-12:
                hit += 1
                i += 1
                j += 1
            elif x < 0:
                j += 1
            else:
                i += 1
        if hit >= need:
            return True
    return False


class Judge:
    """Echo-likeness does not depend on the shift, so it is kept per pair of rows."""

    def __init__(self, gap, t, tol=0.005, share=0.75):
        self.gap, self.t, self.tol, self.share, self.memo = gap, t, tol, share, {}

    def echo(self, w, o):
        k = w["line"], o["line"]
        if k not in self.memo:
            self.memo[k] = echo_like(w["rel"], o["rel"], self.tol, self.share)
        return self.memo[k]

    def __call__(self, w, o, lag):
        """lag = other start minus wearer start. Returns echo, G, V."""
        if self.echo(w, o):
            return True, False, False
        near = abs(o["rel"][:, None] + lag - w["rel"][None, :]).min()
        return False, near < self.gap, abs(w["ipi"] - o["ipi"]) > self.t


SHIFTS = np.concatenate([np.arange(-10, -2, 0.01), np.arange(2, 10, 0.01)]) + 0.005
KEYS = ("all", "echo", "G", "V", "both", "none")


def classes(e, g, v):
    return {"all": 1, "echo": e, "G": g, "V": v, "both": g and v, "none": not (e or g or v)}


def pairs_of(clusters):
    """Every near pair, real and shifted, once: (cluster, wearer, other, lag)."""
    seen, slid = [], []
    for c, (tag, W, O, lo, span) in enumerate(clusters):
        ws = np.array([w["start"] for w in W])
        for o in O:
            for i in np.flatnonzero(abs(o["start"] - ws) < NEAR):
                seen.append((c, W[i], o, o["start"] - ws[i]))
            pos = lo + (o["start"] - lo + SHIFTS) % span
            k, i = np.nonzero(abs(pos[:, None] - ws[None, :]) < NEAR)
            slid += [(c, W[b], o, pos[a] - ws[b]) for a, b in zip(k, i)]
    return seen, slid


def table(clusters, seen, slid, judge):
    dates = sorted({c[0] for c in clusters})
    O = {k: np.zeros(len(dates)) for k in KEYS}
    E = {k: np.zeros(len(dates)) for k in KEYS}
    for src, out, weight in ((seen, O, 1), (slid, E, 1 / len(SHIFTS))):
        for c, w, o, lag in src:
            d = dates.index(clusters[c][0])
            for k, x in classes(*judge(w, o, lag)).items():
                out[k][d] += bool(x) * weight
    return dates, O, E


def redraw(o, e, seed=4, n=10000):
    pick = np.random.default_rng(seed).integers(0, len(o), (n, len(o)))
    with np.errstate(divide="ignore", invalid="ignore"):
        r = o[pick].sum(1) / e[pick].sum(1)
    return np.nanpercentile(r, [2.5, 97.5])


def deal(r, rng):
    n = len(r["rel"])
    k = rng.integers(3, n - 2)
    first = np.zeros(n, bool)
    first[rng.choice(n, k, replace=False)] = True
    out = []
    for m in (first, ~first):
        ip = r["ipis"][:n][m]
        ip = ip[ip > 0]
        out.append(dict(rel=r["rel"][m], ipi=np.median(ip) if len(ip) else np.nan))
    return out


def judge_plain(a, b, gap, t):
    if echo_like(a["rel"], b["rel"], 0.005, 0.75):
        return True, False, False
    return (False, abs(a["rel"][:, None] - b["rel"][None, :]).min() < gap, abs(a["ipi"] - b["ipi"]) > t)


def main(path):
    rows = load(path)
    clusters = select(rows)
    seen, slid = pairs_of(clusters)
    n = sum(len(c[1]) + len(c[2]) for c in clusters)
    print(f"gate: {len(clusters)} clusters, {n} codas, {len(seen)} observed, {len(slid) / len(SHIFTS):.2f} expected")
    if len(clusters) != 65 or n != 2559 or len(seen) != 116 or abs(len(slid) / len(SHIFTS) - 48.4) > 0.3:
        sys.exit("gate failed")

    own = [r for r in rows if r["focal"]]
    gaps = np.concatenate([r["gaps"] for r in own])
    gap = np.quantile(gaps, 0.005)
    long = [r for r in own if len(r["rel"]) >= 6]
    rng = np.random.default_rng(1)
    halves = [deal(r, rng) for r in long]
    t = np.nanquantile([abs(a["ipi"] - b["ipi"]) for a, b in halves], 0.975)
    print(f"limits: gap {gap * 1000:.1f} ms (0.1% quantile {np.quantile(gaps, 0.001) * 1000:.1f}), "
          f"pulse interval {t:.3f} ms, from {len(long)} codas")

    rng = np.random.default_rng(2)
    split = np.array([judge_plain(*deal(long[i], rng), gap, t) for i in rng.integers(0, len(long), 2000)])
    rng = np.random.default_rng(3)
    four = [r for r in own if len(r["rel"]) >= 4]
    echo = []
    for i in rng.integers(0, len(four), 2000):
        r = four[i]
        rel = r["rel"] + rng.uniform(0.005, 0.15) + rng.normal(0, 0.001, len(r["rel"]))
        keep = np.arange(len(rel)) != rng.integers(len(rel))
        ip = r["ipis"][:len(rel)][keep]
        echo.append(judge_plain(r, dict(rel=rel[keep], ipi=np.median(ip[ip > 0]) if (ip > 0).any() else np.nan), gap, t))
    echo = np.array(echo)
    for name, x in (("splits", split), ("echoes", echo)):
        print(f"planted {name}: echo-like {x[:, 0].mean():.3f}, certified G {x[:, 1].mean():.3f}, V {x[:, 2].mean():.3f}")

    judge = Judge(gap, t)
    dates, O, E = table(clusters, seen, slid, judge)
    print("\nclass     observed expected ratio  range           without sw061b")
    keep = np.array([d != "sw061b" for d in dates])
    for k in KEYS:
        o, e = O[k], E[k]
        lo, hi = redraw(o, e)
        print(f"{k:8} {o.sum():8.0f} {e.sum():8.2f} {o.sum() / e.sum():6.2f}  {lo:.2f} to {hi:.2f}   "
              f"{o[keep].sum():4.0f} / {e[keep].sum():5.2f} = {o[keep].sum() / e[keep].sum():.2f}")
    low = [redraw(O[k], E[k])[0] for k in "GV"]
    point = [O[k].sum() / E[k].sum() for k in "GV"]
    void = [k for i, k in ((1, "G"), (2, "V")) if split[:, i].mean() > 0.05 or echo[:, i].mean() > 0.05]
    print("certificates void by the plan (more than 5% of planted fakes pass):", ", ".join(void) or "none")
    print("rule:", "undecided, a certificate is void" if void else "two whales" if min(low) > LIMIT
          else "labels" if max(point) <= LIMIT else "undecided")
    for k in "GV":
        q = E[k].sum() / E["all"].sum()
        print(f"most a mislabel could do by {k}: {116 - O[k].sum() / q:.1f} of 116 pairs (pass rate of shifted pairs {q:.2f})")

    print("\nby date: all, G, V as observed / expected")
    for i, d in enumerate(dates):
        print(d, "  ".join(f"{O[k][i]:.0f}/{E[k][i]:.1f}" for k in ("all", "G", "V")))
    print("\nother limits: echo-like observed/expected, G, V")
    for name, kw in [("echo 3 ms", dict(tol=.003)), ("echo 10 ms", dict(tol=.010)), ("share 60%", dict(share=.6)),
                     ("gap 0.1%", dict(gap=np.quantile(gaps, .001))), ("gap 10 ms", dict(gap=.010)),
                     ("t 0.05", dict(t=.05)), ("t 0.10", dict(t=.10)), ("t 0.20", dict(t=.20))]:
        _, o, e = table(clusters, seen, slid, Judge(**{**dict(gap=gap, t=t), **kw}))
        print(f"{name:11}", "  ".join(f"{o[k].sum():.0f}/{e[k].sum():.1f}={o[k].sum() / e[k].sum():.2f} "
                                     f"({redraw(o[k], e[k])[0]:.2f})" for k in ("echo", "G", "V")))


if __name__ == "__main__":
    main(sys.argv[1])
