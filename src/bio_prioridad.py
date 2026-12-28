"""Seleccionar recorridos de verificación. No se infiere idoneidad para plantar."""

import csv
import json
import math
from pathlib import Path
import numpy as np
from rasterio.warp import transform
from bio_termica import GEO, UTM, project


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    out = Path("results")
    folder = Path("datos")
    source = folder / "2013_05.npz"
    if not source.exists():
        source = Path("..") / source
    with np.load(source) as d:
        a, b, c, d0, e, f = d["affine"]
    assert (a, b, d0, e) == (30, 0, 0, -30)
    cells = read(out / "bio_termica_celdas.csv")
    records = read(folder / "naturalista.csv")
    shapes = json.loads(Path("data/sitios_bio.geojson").read_text(encoding="utf8"))[
        "features"
    ]
    polygons = []
    visits = []
    maps = {}
    for shape in shapes:
        site = shape["properties"]["site"]

        def pixel(x, y):
            return [round((x - c) / 120, 4), round((f - y) / 120, 4)]

        geometry = project(shape["geometry"])["coordinates"]
        border = [
            [[pixel(x, y) for x, y in ring] for ring in poly] for poly in geometry
        ]
        obs = [
            o
            for o in records
            if o["site"] == site
            and o["captive"] == "0"
            and o["quality"] in ("research", "needs_id")
            and "2023" <= o["date"][:4] <= "2026"
            and 0 < float(o["accuracy"] or 0) <= 30
        ]
        X, Y = (
            transform(
                GEO, UTM, [float(o["lon"]) for o in obs], [float(o["lat"]) for o in obs]
            )
            if obs
            else ([], [])
        )
        subset = [r for r in cells if r["site"] == site]
        q75 = float(np.quantile([float(r["temp_recent"]) for r in subset], 0.75))
        med = float(np.median([float(r["ndvi_recent"]) for r in subset]))
        q25 = float(np.quantile([float(r["temp_rel"]) for r in subset], 0.25))
        selected = []
        grid = []
        for r in sorted(subset, key=lambda r: -float(r["temp_recent"])):
            i, j = int(r["row"]), int(r["col"])
            x, y = c + 120 * (j + 0.5), f - 120 * (i + 0.5)
            heat = float(r["temp_recent"])
            green = float(r["ndvi_recent"])
            hits = round(float(r["hot_recent"]) * int(r["n_recent"]))
            candidate = heat > 0 and heat >= q75 and hits >= 6 and green < med
            chosen = (
                candidate
                and int(r["pixels"]) == 16
                and len(selected) < 3
                and all(math.hypot(i - u, j - v) >= 2 for u, v in selected)
            )
            code = ""
            if chosen:
                selected.append((i, j))
                code = ("J" if site == "johnson" else "Y") + str(len(selected))
                dates = {
                    o["date"]
                    for o, u, v in zip(obs, X, Y)
                    if math.hypot(u - x, v - y) <= 180
                }
                # Describe effort as a range; avoid identifying individual records.
                coverage = (
                    "0–4" if len(dates) < 5 else "5–14" if len(dates) < 15 else "15+"
                )
                lon, lat = transform(UTM, GEO, [x], [y])
                visit = dict(
                    site=site,
                    id=code,
                    lat=round(lat[0], 5),
                    lon=round(lon[0], 5),
                    exceso_C=round(heat, 2),
                    ndvi=round(green, 3),
                    tomas_calidas=hits,
                    tomas_validas=int(r["n_recent"]),
                    dias_inat_180m=coverage,
                )
                visits.append(visit)
                print(visit)
            item = dict(
                site=site,
                row=i,
                col=j,
                temp=round(heat, 3),
                ndvi=round(green, 4),
                hot=hits,
                total=int(r["n_recent"]),
                candidate=bool(candidate),
                code=code,
                cool=bool(float(r["temp_rel"]) <= q25),
                longterm=round(float(r["temp_rel"]), 3),
            )
            grid.append(item)
            lon, lat = transform(
                UTM,
                GEO,
                [x - 60, x + 60, x + 60, x - 60, x - 60],
                [y + 60, y + 60, y - 60, y - 60, y + 60],
            )
            polygons.append(
                dict(
                    type="Feature",
                    geometry=dict(type="Polygon", coordinates=[list(zip(lon, lat))]),
                    properties=item,
                )
            )
        maps[site] = dict(
            border=border,
            cells=grid,
            q75=round(q75, 3),
            q25=round(q25, 3),
            med=round(med, 4),
        )
        print(site, len(subset), sum(r["candidate"] for r in grid), q75, med)
    with (out / "bio_recorridos.csv").open("w", encoding="utf-8-sig", newline="") as f2:
        w = csv.DictWriter(f2, visits[0].keys())
        w.writeheader()
        w.writerows(visits)
    (out / "bio_mapa.json").write_text(
        json.dumps(maps, ensure_ascii=False), encoding="utf8"
    )
    (out / "bio_cuadricula.geojson").write_text(
        json.dumps(dict(type="FeatureCollection", features=polygons)), encoding="utf8"
    )


if __name__ == "__main__":
    main()
