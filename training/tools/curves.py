"""Plot actual training scores from one or more run directories, never benchmark games."""
import argparse
import gzip
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

p = argparse.ArgumentParser()
p.add_argument("directories", nargs="+", type=Path)
p.add_argument("--output", default="learning.png")
p.add_argument("--window", type=int, default=100)
p.add_argument("--updates", action="store_true")
args = p.parse_args()
if args.window < 1:
    p.error("window must be positive")

fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")
for directory in args.directories:
    runs = []
    for path in sorted(directory.glob("*/training.csv.gz")):
        meta = json.loads(path.with_name("metadata.json").read_text())
        if meta["status"] != "complete":
            continue
        with gzip.open(path, "rt") as f:
            rows = list(csv.DictReader(f))
        x = np.array([float(r["update" if args.updates else "seconds"]) for r in rows])
        assert len(x) == meta["updates"] and np.all(np.diff(x) > 0)
        sums = np.r_[0., np.cumsum([int(r["points"]) for r in rows])]
        end = np.arange(1, len(sums))
        start = np.maximum(0, end - args.window)
        y = (sums[end] - sums[start]) / (10 * (end - start))
        runs.append((x, y))
    if not runs:
        p.error(f"No complete runs in {directory}")
    grid = np.geomspace(max(x[0] for x,y in runs), min(x[-1] for x,y in runs), 5000)
    avg = np.mean([np.interp(grid, x, y) for x,y in runs], axis=0)
    line, = ax.plot(grid, avg, lw=3, label=f"{directory.name} (n={len(runs)})")
    for x,y in runs:
        ax.plot(x, y, color=line.get_color(), alpha=.2, lw=.8, zorder=1)
ax.set(xscale="log", xlabel="Updates" if args.updates else "Seconds per model",
       ylabel="Points per 100 training pieces", title=f"Trailing {args.window:,} updates, or all available")
ax.legend()
ax.grid(alpha=.2)
fig.savefig(args.output, dpi=160)
