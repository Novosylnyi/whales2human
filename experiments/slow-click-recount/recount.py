"""Recount of T-2258 from its text. Usage: recount.py MTAB.Rd [circles.csv]

circles.csv (made by drawing.py): whale,kind,sec,depth,step with kind circle or end.
Without it only the counts that need the tables alone are printed.
"""
import csv
import hashlib
import sys
import warnings

import numpy as np
import rdata

warnings.filterwarnings("ignore")
WHALES = ["sw05_196a", "sw05_199a", "sw05_199b", "sw05_199c", "sw10_147a", "sw10_149a"]
SHA = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
GAP = {"sw05_199c": (7246, 8976)}
BASE = dict(climb=18.0, deeper=10.0, share=0.2, same_minute=False, clicking=False)


def load(path):
    assert hashlib.sha256(open(path, "rb").read()).hexdigest() == SHA, "other version of the table"
    m = rdata.read_rda(path)["mtab"]
    tag = m["Tag_ID"].astype(str)
    out = {}
    for w in WHALES:
        s = m[tag == w].sort_values("sfromtot")
        out[w] = {k: s[c].to_numpy(float) for k, c in
                  dict(t="sfromtot", z="depth_first", buzz="nBUZZ", rc="RC_prop").items()}
    return out


def dives(t, z):
    """(first, last) row of each dive with a surface row on both sides."""
    found, i, n = [], 0, len(z)
    while i < n:
        if not z[i] > 10:
            i += 1
            continue
        j = i
        while j + 1 < n and z[j + 1] > 10:
            j += 1
        if j > i and i > 0 and j + 1 < n and z[i - 1] <= 10 and z[j + 1] <= 10 \
                and np.all(np.abs(np.diff(t[i - 1:j + 2]) - 60) < 5):
            found.append((i, j))
        i = j + 1
    return found


def moments(T, whale, end, o):
    t, z, b = T["t"], T["z"], T["buzz"]
    sound = np.isfinite(b) & (t + 60 <= end)
    if whale in GAP:
        a, c = GAP[whale]
        sound &= ~((t < c) & (t + 60 > a))
    rows, dive, out = [], [], []
    for d, (i, j) in enumerate(dives(t, z)):
        for r in range(i + 1, j + 1):
            if z[r] >= 30 and z[r - 1] - z[r] >= o["climb"] and sound[r:j + 1].all():
                again = (z[r + 1:j + 1] > z[r] + o["deeper"]).any() or (b[r + 1:j + 1] > 0).any()
                if o["same_minute"]:
                    again = again or b[r] > 0
                rows.append(r)
                dive.append(d)
                out.append(bool(again))
    return np.array(rows, int), np.array(dive, int), np.array(out, float)


def expected(T, rows, dive, out, o):
    z, up, on = T["z"][rows], T["z"][rows - 1] - T["z"][rows], T["rc"][rows] > 6
    e = np.full(len(rows), np.nan)
    for k in range(len(rows)):
        tol = max(10.0, o["share"] * z[k])
        dz, du = np.abs(z - z[k]), np.abs(up - up[k])
        ok = (dive != dive[k]) & (dz <= tol) & (du <= 18)
        if o["clicking"]:
            ok &= on == on[k]
        cost = np.where(ok, dz / tol + du / 18, np.inf)
        got = []
        for d in np.unique(dive[ok]):
            at = np.flatnonzero(dive == d)
            got.append(out[at[np.argmin(cost[at])]])
        if got:
            e[k] = np.mean(got)
    return e


def prepare(tables, ends, **change):
    o = {**BASE, **change}
    P = {}
    for w in WHALES:
        rows, dive, out = moments(tables[w], w, ends.get(w, np.inf), o)
        P[w] = dict(rows=rows, dive=dive, out=out, e=expected(tables[w], rows, dive, out, o), t=tables[w]["t"][rows])
    return P


def turned(p, mark):
    """(cases, seen, expected, score of every turn) of one whale. The first entry is no turn."""
    n = len(mark)
    if not n or not mark.any():
        return 0, 0.0, 0.0, np.zeros(1)
    M = mark[(np.arange(n)[None, :] - np.arange(n)[:, None]) % n]
    starts = np.flatnonzero(np.r_[True, np.diff(p["dive"]) != 0])
    lengths = np.diff(np.r_[starts, n])
    score = np.zeros(n)
    for s, l in zip(starts, lengths):
        block = M[:, s:s + l]
        first = s + block.argmax(1)
        use = block.any(1) & np.isfinite(p["e"][first])
        score += np.where(use, np.nan_to_num(p["e"][first]) - p["out"][first], 0)
        if s == 0:
            real = []
        if use[0]:
            real.append(first[0])
    real = np.array(real, int)
    return len(real), p["out"][real].sum(), p["e"][real].sum(), score


def combine(parts):
    """Exact chance that independent turns reach the real score."""
    size = 10000
    dist, low, goal = np.ones(1), 0, 0
    for *_, s in parts:
        k = np.round(s * size).astype(int)
        h = np.bincount(k - k.min()) / len(k)
        n = len(dist) + len(h) - 1
        f = np.fft.irfft(np.fft.rfft(dist, 1 << n.bit_length()) * np.fft.rfft(h, 1 << n.bit_length()), 1 << n.bit_length())
        dist, low, goal = np.maximum(f[:n], 0), low + k.min(), goal + k[0]
    slack = len(parts)  # rounding of each whale
    return min(1.0, dist[max(0, goal - low - slack):].sum())


def score(P, marks, leave=None):
    parts = [turned(P[w], marks[w]) for w in WHALES if w != leave]
    n, seen, exp = (sum(p[i] for p in parts) for i in range(3))
    return n, seen, exp, combine(parts), [(p[0], p[1], p[2]) for p in parts]


def mark(P, seconds):
    out = {}
    for w in WHALES:
        t, s = P[w]["t"], np.sort(seconds.get(w, np.array([])))
        out[w] = np.searchsorted(s, t + 60, "left") > np.searchsorted(s, t, "left")
    return out


def say(name, r):
    print(f"{name:<52}{r[0]:>4} cases {sum(p[0] > 0 for p in r[4])} whales  seen {r[1]:>2.0f}  expected {r[2]:>5.2f}  chance {r[3]:.4f}")


def tables_only(tables, ends):
    P = prepare(tables, ends)
    print("whale, dives, moments, hunts again after clicking and after silent moments")
    total = np.zeros(4)
    for w in WHALES:
        p, on = P[w], tables[w]["rc"][P[w]["rows"]] > 6
        c = np.array([p["out"][on].sum(), on.sum(), p["out"][~on].sum(), (~on).sum()])
        total += c
        print(f"{w}  {len(dives(tables[w]['t'], tables[w]['z']))}  {len(on)}  {c[0]:.0f}/{c[1]}  {c[2]:.0f}/{c[3]}")
    print("all  %d/%d clicking, %d/%d silent" % tuple(total))
    rng = np.random.default_rng(20261223)
    for name, silent, click in (("marks follow silence only", 28 / 180, 8 / 694), ("control, one rate", 36 / 874, 36 / 874)):
        got = []
        for _ in range(1000):
            marks = {w: rng.random(len(P[w]["rows"])) < np.where(tables[w]["rc"][P[w]["rows"]] > 6, click, silent) for w in WHALES}
            got.append(score(P, marks)[:4])
        g = np.array(got)
        print(f"C2 {name}: {np.mean(g[:, 3] < .05):.3f} of 1000 worlds below .05; "
              f"mean cases {g[:, 0].mean():.1f}, seen {g[:, 1].mean():.1f}, expected {g[:, 2].mean():.1f}")


def place(T, circles, step, how, limit=15.0, shift=0.0, rng=None):
    """Seconds of the circles. how: depth (rule of T-2258), clock, or draw."""
    t, z, out = T["t"], T["z"], []
    for mid, depth in circles:
        mid = mid + shift
        s = mid + np.arange(-(step // 2) * 2, step + 1, 2)
        s = s[(s >= t[0]) & (s <= t[-1])]
        if how == "clock":
            if t[0] <= mid <= t[-1]:
                out.append(mid)
            continue
        if not len(s):
            continue
        off = np.abs(np.interp(s, t, z) - depth)
        if how == "depth":
            k = np.argmin(off + .02 * np.abs(s - mid))
            if (off <= limit).any():
                out.append(s[k])
        else:
            near = (off <= limit) & (np.abs(s - mid) <= step / 2)
            if near.any():
                out.append(rng.choice(s[near]))
            elif (off <= limit).any():
                out.append(s[np.argmin(off)])
    return np.array(out)


def main():
    tables = load(sys.argv[1])
    if len(sys.argv) < 3:
        print("No drawing: the end of the drawn curve is not applied and no slow click is scored.")
        tables_only(tables, {})
        return
    circles, ends, step = {w: [] for w in WHALES}, {}, {}
    for r in csv.DictReader(open(sys.argv[2])):
        w = r["whale"]
        step[w] = float(r["step"])
        if r["kind"] == "end":
            ends[w] = float(r["sec"])
        else:
            circles[w].append((float(r["sec"]), float(r["depth"])))
    tables_only(tables, ends)

    def seconds(how, **k):
        return {w: place(tables[w], circles[w], step[w], how, **k) for w in WHALES}
    P, S = prepare(tables, ends), seconds("depth")
    print("circles", {w: (len(circles[w]), len(S[w])) for w in WHALES})
    base = score(P, mark(P, S))
    say("A literal recount", base)
    for w, p in zip(WHALES, base[4]):
        print(f"  {w} {p[0]} {p[1]:.0f} {p[2]:.2f}")
    diff = [p[2] - p[1] for p in base[4] if p[0] and abs(p[2] - p[1]) > 1e-9]
    print("  whales lower / higher than expected", sum(d > 0 for d in diff), sum(d < 0 for d in diff))
    for w in WHALES:
        say("B5 without " + w, score(P, mark(P, S), leave=w))
    rng = np.random.default_rng(20261223)
    got = np.array([score(P, mark(P, seconds("draw", rng=rng)))[:4] for _ in range(2000)])
    print(f"B1 draws below .05: {np.mean(got[:, 3] < .05):.3f}; median chance {np.median(got[:, 3]):.4f}; "
          f"5-95% {np.quantile(got[:, 3], .05):.4f}-{np.quantile(got[:, 3], .95):.4f}; seen {np.bincount(got[:, 1].astype(int))}")
    for name, k in (("clock alone", dict(how="clock")), ("limit 10 m", dict(how="depth", limit=10.)), ("limit 20 m", dict(how="depth", limit=20.)),
                    ("clock -30 s", dict(how="depth", shift=-30.)), ("clock +30 s", dict(how="depth", shift=30.))):
        say("B2 " + name, score(P, mark(P, seconds(**k))))
    for name, k in (("B3 buzz in the same minute counts", dict(same_minute=True)), ("B4 climb 12 m", dict(climb=12.)), ("B4 climb 24 m", dict(climb=24.)),
                    ("B4 deeper by 5 m", dict(deeper=5.)), ("B4 deeper by 20 m", dict(deeper=20.)), ("B4 depth 15%", dict(share=.15)),
                    ("B4 depth 30%", dict(share=.3)), ("C1 alike also in clicking", dict(clicking=True))):
        Q = prepare(tables, ends, **k)
        say(name, score(Q, mark(Q, S)))


if __name__ == "__main__":
    main()
