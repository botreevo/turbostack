"""Keep groups independent. Each size partitions every lineage in manifest order."""
import json
from pathlib import Path

def configs():
    manifest = Path(__file__).resolve().parents[1] / "results/zen-lineages.json"
    groups = json.loads(manifest.read_text())["groups"]
    return {
        f"{name}-{size}-{start // size}": ids[start:start + size]
        for size in (16, 8, 4, 2, 1)
        for name, ids in groups.items()
        for start in range(0, 16, size)
    }
