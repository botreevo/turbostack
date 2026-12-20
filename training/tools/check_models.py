"""Verify the frozen pool, lineage membership and stride-one pilot."""
import csv, hashlib, json
from pathlib import Path

manifest = json.loads(Path("results/zen-lineages.json").read_text())
groups = manifest["groups"]
assert len(groups) == 4 and all(len(v) == 16 for v in groups.values())
assert sorted(sum(groups.values(), [])) == list(range(64))
for i in range(64):
    data = Path(f"models/{i:02}.bin").read_bytes()
    assert len(data) == 19972 and hashlib.sha256(data).hexdigest() == manifest["sha256"][str(i)]
with open("results/stride.csv") as f:
    rows = [r for r in csv.DictReader(f) if r["model"] == "zen-slide"]
assert len(rows) == 4
for r in rows:
    data = Path("models/slide-%03d.bin" % int(r["id"])).read_bytes()
    assert len(data) == 69124 and hashlib.sha256(data).hexdigest() == r["sha256"]
print("Verified 64 baseline and 4 sliding checkpoints")
