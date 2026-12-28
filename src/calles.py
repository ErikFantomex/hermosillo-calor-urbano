from serie_base import *
import csv, time

chosen = []
for row in csv.DictReader(open("results/cuadricula.csv", encoding="utf-8-sig")):
    if row["candidata"] != "1":
        continue
    x, y = float(row["lon"]), float(row["lat"])
    if any(np.hypot(x - lon, (y - lat) * 1.14) < 0.01535 for lon, lat in chosen):
        continue
    chosen.append((x, y))
    if len(chosen) > 24:
        break
    fn = Path("datos/" + row["id"] + ".osm")
    try:
        if not fn.exists():
            fn.write_bytes(
                get(
                    "https://api.openstreetmap.org/api/0.6/map",
                    params={
                        "bbox": f"{x - 0.004},{y - 0.0036},{x + 0.004},{y + 0.0036}"
                    },
                ).content
            )
            time.sleep(1)
        root = ET.parse(fn)
        tags = [
            {t.get("k"): t.get("v") for t in w.findall("tag")}
            for w in root.findall("way")
        ]
        print(
            row["id"],
            list(set(t["landuse"] for t in tags if "landuse" in t)),
            sum(t.get("highway") == "residential" for t in tags),
            list(
                dict.fromkeys(t["name"] for t in tags if "highway" in t and "name" in t)
            )[:3],
        )
    except Exception as e:
        print(type(e))
