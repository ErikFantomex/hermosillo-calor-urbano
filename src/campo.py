import csv, math, xml.etree.ElementTree as ET
from pathlib import Path

out = Path("results")
rows = []
for row in csv.DictReader((out / "cuadricula.csv").open(encoding="utf-8-sig")):
    p = Path("datos/" + row["id"] + ".osm")
    if not p.exists():
        continue
    root = ET.parse(p)
    pts = {
        n.get("id"): (
            (float(n.get("lon")) - float(row["lon"])) * 97300,
            (float(n.get("lat")) - float(row["lat"])) * 110850,
        )
        for n in root.findall("node")
    }
    names = {}
    uses = set()
    for w in root.findall("way"):
        t = {x.get("k"): x.get("v") for x in w.findall("tag")}
        if t.get("landuse"):
            uses.add(t["landuse"])
        if t.get("highway") != "residential" or "name" not in t:
            continue
        a = [pts[x.get("ref")] for x in w.findall("nd")]
        for (x, y), (u, v) in zip(a, a[1:]):
            dx = u - x
            dy = v - y
            f = max(0, min(1, -(x * dx + y * dy) / (dx**2 + dy**2 + 1e-10)))
            d = math.hypot(x + f * dx, y + f * dy)
            if d <= 150:
                names[t["name"]] = min(d, names.get(t["name"], 999))
    names = sorted(names, key=names.get)
    active = len(names) >= 2 and not uses.intersection({"military", "industrial"})
    row.update(
        revisar=int(active),
        calles=" / ".join(names[:3]),
        vias=len(names),
        usos_cercanos=", ".join(sorted(uses)),
    )
    print(row["id"], row["anomalia"], row["ndvi"], active, row["calles"])
    rows.append(row)
with (out / "recorridos.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys())
    w.writeheader()
    w.writerows(rows)
