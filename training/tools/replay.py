"""Replay registered protocols from the training directory without overwriting saved results."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess, sys, os
from run import configs

def play(task):
    program, label, block, members = task
    path = Path("replay") / label
    path.parent.mkdir(parents=True, exist_ok=True)
    args = ["build/" + program, str(block)] + [f"models/{i:02}.bin" for i in members]
    with path.open("w") as out:
        subprocess.run(args, stdout=out, check=True)

mode = sys.argv[1]
if mode == "mirror":
    jobs = [("mirror", f"symmetry/{i}.csv", 0, [i]) for i in range(64)]
elif mode == "duel":
    jobs = [("eval", f"duel/{i}-{tag}.csv", i, range(64) if tag == "all" else [tag])
            for i in range(8) for tag in ("all", 38, 39, 49, 63)]
elif mode == "sweep":
    jobs = [("sweep", f"data/{name}.csv", 0, ids) for name,ids in configs().items()]
else:
    raise SystemExit("Choose mirror, duel or sweep")
with ThreadPoolExecutor(int(os.environ.get("WORKERS",4))) as pool:
    list(pool.map(play, jobs))
