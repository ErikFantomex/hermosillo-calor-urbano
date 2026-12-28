"""Check the published snapshot using only the standard library."""

import csv
from pathlib import Path


def read(name):
    with Path("results", name + ".csv").open(encoding="utf-8-sig") as source:
        return list(csv.DictReader(source))


obs = read("observaciones")
assert len({r["escena"] for r in obs}) == 28
assert len({(r["sitio"], r["fecha"]) for r in obs}) == 196
assert sum(bool(r["brecha"]) for r in obs) == 188
for lo, hi in [(2013, 2018), (2020, 2026)]:
    v = [
        float(r["brecha"])
        for r in obs
        if r["sitio"] == "Yáñez" and lo <= int(r["fecha"][:4]) <= hi
    ]
    assert len(v) == 2 * (hi - lo + 1) and round(sum(v) / len(v), 2) == 2.35
assert sum(int(x["candidata"]) for x in read("cuadricula")) == 180
assert len(read("visitas")) == 8
assert "DATASET" not in Path("docs/index.html").read_text(encoding="utf8")
print("Snapshot OK")
