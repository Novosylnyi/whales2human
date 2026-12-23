"""What does the tag wearer do in the 3 s before a joint coda start? Rules are in plan.md.

python3 -I score.py count  retag.csv            who qualifies, no movement read
python3 -I score.py power  retag.csv            made-up movement on the real starts
python3 -I score.py score  retag.csv S06_FOLDER the planned score
"""
import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

TABLE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MOTION = {  # SHA-256 of the S06 v2 files, from experiments/*.sha256
    "sw061b": ("sw15_061bprh10.mat", "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861"),
    "sw078a": ("sw15_078aprh10.mat", "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c"),
    "sw085a": ("sw15_085aprh10.mat", "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc"),
    "sw090a": ("sw15_090aprh10.mat", "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371"),
    "sw091a": ("sw15_091aprh10.mat", "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e"),
    "sw097a": ("sw15_097aprh10.mat", "10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5"),
    "sw100b": ("sw15_100bprh10.mat", "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b"),
    "sw103a": ("sw16_103aprh10.mat", "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d"),
    "sw106a": ("sw14_106aprh10.mat", "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c"),
    "sw115b": ("sw16_115bprh10.mat", "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274"),
    "sw133a": ("sw16_133aprh10.mat", "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261"),
    "sw134a": ("sw16_134aprh13.mat", "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6"),
}
JOINT, CLEAR, REACH = .15, 3., 600.
NAMES = ["turn", "roll", "depth", "effort"]
DRAWS = 9999


def check(path, digest):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} is not the pinned version")


def read(path):
    """Codas by tag: start, wearer?, click times, gaps."""
    check(path, TABLE)
    tags = defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8")):
        if r["Focal"] == "":
            continue
        gaps = [g for g in (float(r[f"ICI{k}"] or 0) for k in range(1, 41)) if g > 0]
        start = float(r["TsTo"])
        tags[r["Tag"]].append((start, float(r["Focal"]) == 1, start + np.cumsum([0.] + gaps), np.array(gaps)))
    return tags


def copied(x, own):
    for y in own:
        if abs(y[0] - x[0]) < 4 and np.abs(x[2][:, None] - y[2][None]).min() <= .001:
            return True
        if abs(y[0] - x[0]) < 2 and len(x[3]) == len(y[3]) and np.all(np.abs(x[3] - y[3]) <= .01):
            return True
    return False


def bin_of(gap):
    return int(np.digitize(gap, [1.5, 3, 10]))


def select(tags):
    """One tag a date. Returns tag -> (joint, lone), each a list of (start, bin of own pause)."""
    by_day = defaultdict(list)
    for tag in sorted(tags):
        by_day[tag[:5]].append(tag)
    out = {}
    for group in by_day.values():
        tag = max(group, key=lambda t: sum(c[1] for c in tags[t]))
        own = [c for c in tags[tag] if c[1]]
        other = [c for c in tags[tag] if not c[1] and not copied(c, own)]
        joint, lone = [], []
        for c in own:
            t = c[0]
            partner = [x for x in other if abs(x[0] - t) < JOINT]
            if any(((x[2] >= t - CLEAR) & (x[2] < t)).any() for x in other if not any(x is y for y in partner)):
                continue
            before = [k for y in own if y is not c for k in y[2] if k < t]
            item = (t, bin_of(t - max(before)) if before else 3)
            if partner:
                joint.append(item)
            elif not any(0 <= x[0] - t < CLEAR for x in other):
                lone.append(item)
        out[tag] = joint, lone
    return out


def sets(chosen, usable=lambda tag, t: True):
    """Each joint start with the lone starts of the same tag, pause bin and 10 minutes."""
    found = []
    for tag, (joint, lone) in chosen.items():
        for t, b in joint:
            match = [u for u, c in lone if c == b and abs(u - t) <= REACH and usable(tag, u)]
            if match and usable(tag, t):
                found.append((tag, t, match))
    return found


def analyse(rows, seed=1):
    """rows: (tag, joint vector, matrix of lone vectors). Mean within-set difference by measure and combined.

    Chance: within a set any member may be the joint one. Two-sided.
    Interval: dates redrawn 4,000 times."""
    rng = np.random.default_rng(seed)
    real = np.array([j - m.mean(0) for _, j, m in rows])
    draws = np.zeros((DRAWS, real.shape[1]))
    for _, j, m in rows:
        pool = np.vstack([j, m])
        n = len(pool)
        diff = pool - (pool.sum(0) - pool) / (n - 1)
        draws += diff[rng.integers(n, size=DRAWS)]
    draws /= len(rows)
    mean = real.mean(0)
    p = (1 + (np.abs(draws) >= np.abs(mean) - 1e-12).sum(0)) / (DRAWS + 1)
    days = sorted({r[0] for r in rows})
    sums = np.array([real[[r[0] == d for r in rows]].sum(0) for d in days])
    count = np.array([sum(r[0] == d for r in rows) for d in days])
    pick = rng.integers(len(days), size=(4000, len(days)))
    boot = sums[pick].sum(1) / count[pick].sum(1)[:, None]
    return mean, p, np.percentile(boot, [2.5, 97.5], axis=0), dict(zip(days, zip(count, sums / count[:, None])))


def combine(raw):
    return np.append(raw, raw.mean())


def motion(folder, tag):
    from scipy.io import loadmat
    name, digest = MOTION[tag]
    path = Path(folder) / name
    check(path, digest)
    m = loadmat(path, variable_names=["fs", "p", "roll", "A", "M", "Aw", "Mw"])
    fs = float(m["fs"].squeeze())
    acc = m["A"] if "A" in m else m["Aw"]
    return fs, m["p"].ravel(), m["roll"].ravel(), acc, m["M"] if "M" in m else m["Mw"]


def measure(track, t, shift=0.):
    """Four numbers in [t-3, t-0.2] minus the same in [t-9, t-6.2]. None if a sample is missing."""
    fs, p, roll, acc, mag = track
    values = []
    for start in (t - 3 - shift, t - 9 - shift):
        a, b = int(np.ceil(start * fs)), int(np.floor((start + 2.8) * fs))
        if a < 0 or b >= len(p):
            return None
        w = slice(a, b + 1)
        if not all(np.isfinite(x[w]).all() for x in (p, roll, acc, mag)):
            return None
        u, v = mag[a], mag[b]
        turn = np.degrees(np.arccos(np.clip(u @ v / np.linalg.norm(u) / np.linalg.norm(v), -1, 1)))
        step = np.diff(acc[w], axis=0)
        values.append([turn, np.degrees(abs(np.angle(np.exp(1j * (roll[b] - roll[a]))))), abs(p[b] - p[a]),
                       .5 * np.log((step ** 2).sum(1).mean() + 1e-12)])
    return np.array(values[0]) - np.array(values[1])


def table(rows):
    mean, p, ci, days = analyse(rows)
    for k, name in enumerate(NAMES + ["COMBINED"]):
        print(f"{name:9} {mean[k]:+.3f} SD ({ci[0, k]:+.3f} to {ci[1, k]:+.3f}) p {p[k]:.4f}")
    for d, (n, v) in days.items():
        print(f"  {d} n {n:2} combined {v[-1]:+.3f}")
    return mean, p, ci


def planted(found, shift, rng, heavy=4, bout=.5):
    """Made-up standard scores, heavy tails, half of the variance shared by starts within 30 s."""
    cache, rows = {}, []

    def value(tag, t):
        key = tag, round(t, 4)
        if key not in cache:
            group = tag, int(t // 30), "bout"
            if group not in cache:
                cache[group] = rng.standard_normal(4)
            own = rng.standard_t(heavy, 4) / np.sqrt(heavy / (heavy - 2))
            cache[key] = np.sqrt(bout) * cache[group] + np.sqrt(1 - bout) * own
        return cache[key]
    for tag, t, match in found:
        rows.append((tag, combine(value(tag, t) + shift), np.array([combine(value(tag, u)) for u in match])))
    return rows


def main():
    mode, source = sys.argv[1:3]
    chosen = select(read(source))
    found = sets(chosen)
    if mode == "count":
        for tag, (joint, lone) in chosen.items():
            print(tag, "joint", len(joint), "lone", len(lone), "matched", sum(f[0] == tag for f in found))
        print("matched joint starts", len(found), "dates", len({f[0] for f in found}))
    elif mode == "power":
        global DRAWS
        DRAWS = 999
        print("shift of every measure (SD): share with p < .02 for COMBINED, and mean, 2.5% and 97.5% of its size")
        for shift in (0, .1, .2, .3, .4, .5):
            rng = np.random.default_rng(int(shift * 100) + 5)
            got = [(r[0][-1], r[1][-1]) for r in (analyse(planted(found, shift, rng), i) for i in range(400))]
            size, p = np.array(got).T
            print(f"{shift:.1f}: {np.mean(p < .02):.3f}   {size.mean():+.3f} ({np.percentile(size, 2.5):+.3f} to {np.percentile(size, 97.5):+.3f})")
    else:
        folder = sys.argv[3]
        tracks = {tag: motion(folder, tag) for tag in {f[0] for f in found}}
        for label, shift in (("PLANNED SCORE", 0.), ("CHECK 6 s earlier", 6.)):
            raw = {(tag, t): measure(tracks[tag], t, shift) for tag in tracks for part in chosen[tag] for t, _ in part}
            scale = {tag: np.std([v for (g, t), v in raw.items() if g == tag and v is not None
                                  and any(t == u for u, _ in chosen[tag][1])], axis=0, ddof=1) for tag in tracks}
            kept = sets(chosen, lambda tag, t: tag in tracks and raw[tag, t] is not None)
            rows = [(tag, combine(raw[tag, t] / scale[tag]), np.array([combine(raw[tag, u] / scale[tag]) for u in m]))
                    for tag, t, m in kept]
            print(label, "sets", len(rows), "of", len(found))
            table(rows)
            if not shift:
                print("without sw061b")
                table([r for r in rows if r[0] != "sw061b"])


if __name__ == "__main__":
    main()
