"""Run the planned score on made-up S06 files. python3 -I selftest.py retag.csv
Quiet swimming on every tag, then the same with a 40 degree roll in the last 3 s before joint starts."""
import runpy
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.io import savemat

table = sys.argv[1]
S = runpy.run_path(str(Path(__file__).with_name("score.py")))
chosen = S["select"](S["read"](table))
for turn in (0, 40):
    rng = np.random.default_rng(3)
    with tempfile.TemporaryDirectory() as folder:
        for tag, (name, _) in S["MOTION"].items():
            joint, lone = chosen[tag]
            n = int((max(t for t, _ in joint + lone) + 30) * 10)
            roll = np.radians(np.cumsum(rng.normal(0, .5, n)))
            for t, _ in joint:
                k = int(t * 10)
                roll[k - 30:] += np.radians(turn) * np.clip(np.arange(n - k + 30) / 28, 0, 1)
            mag = np.stack([np.full(n, .3), np.sin(roll), np.cos(roll)], 1)
            roll = np.angle(np.exp(1j * roll))
            savemat(Path(folder) / name, {"fs": 10., "p": 20 + np.cumsum(rng.normal(0, .05, n))[:, None],
                                          "roll": roll[:, None], "M": mag, "A": mag + rng.normal(0, .02, (n, 3))})
        S["main"].__globals__["check"] = lambda *_: None
        sys.argv = ["score.py", "score", table, folder]
        print("=== planted roll", turn)
        S["main"]()
