"""Controles de muestreo, reclasificación taxonómica y distribución de buffel."""

import csv
from collections import Counter, defaultdict
from pathlib import Path
import random
import numpy as np
from rasterio.warp import transform
from bio_tendencias import prepare, strata, compare


def read(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save(n, rows):
    with open(f"results/bio_{n}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def sensitivity(rng, rows):
    periods = [[r for r in rows if lo <= r["year"] <= lo + 2] for lo in (2020, 2023)]
    draws, _ = compare(*periods)
    samples = []
    for side in periods:
        units = strata(side)
        sets = [(list(units[m].values()), n) for m, n in draws.items() if n]
        samples.append(
            [
                len(set().union(*(z for pool, n in sets for z in rng.sample(pool, n))))
                for _ in range(5000)
            ]
        )
    diff = np.subtract(samples[1], samples[0])
    return dict(
        n=sum(draws.values()),
        p025=int(np.percentile(diff, 2.5, method="nearest")),
        p975=int(np.percentile(diff, 97.5, method="nearest")),
    )


def run():
    rng = random.Random(20261227)
    obs = prepare(read("datos/naturalista.csv"))
    used = [r for r in obs if r["use"]]
    names = {
        r["species_id"]: r["scientific_name"] for r in used if r["rank"] == "species"
    }
    bysp = defaultdict(list)
    for r in used:
        bysp[r["species_id"]].append(r)
    species = []
    for i, rr in bysp.items():
        x = rr[0]
        name = names.get(i, " ".join(x["scientific_name"].split()[:2]))
        species.append(
            dict(
                taxon_id=i,
                nombre=name,
                grupo=x["iconic"],
                polinizador_potencial=int("potenciales" in x["groups"]),
                johnson=sum(z["site"] == "johnson" for z in rr),
                proyecto_19389=sum(z["in_project"] == "1" for z in rr),
                yanez=sum(z["site"] == "yanez" for z in rr),
            )
        )
    save("inventario", sorted(species, key=lambda r: r["nombre"]))
    results = []
    for key in ["johnson", "19389", "yanez"]:
        local = [
            r
            for r in used
            if (r["site"] == key if key != "19389" else r["in_project"] == "1")
        ]
        row = dict(universo=key, **sensitivity(rng, local))
        print(row)
        results.append(row)
    save("sensibilidad", results)
    valid = {
        (r["site"], int(r["row"]), int(r["col"]))
        for r in read("results/bio_termica_celdas.csv")
    }
    source = Path("datos/2013_05.npz")
    if not source.exists():
        source = Path("..") / source
    with np.load(source) as d:
        a, _, x0, _, e, y0 = d["affine"]
    x, y = transform(
        "+proj=longlat +datum=WGS84",
        "+proj=utm +zone=12 +datum=WGS84",
        [float(o["lon"]) for o in used],
        [float(o["lat"]) for o in used],
    )
    for o, u, v in zip(used, x, y):
        cell = o["site"], int((v - y0) // (4 * e)), int((u - x0) // (4 * a))
        o["cell"] = (
            cell if cell in valid and 0 < float(o["accuracy"] or 0) <= 30 else None
        )
    rows = []
    for site in ["johnson", "yanez"]:
        for start, end in [
            (2013, 2017),
            (2018, 2020),
            (2021, 2023),
            (2024, 2024),
            (2025, 2026),
        ]:
            local = [r for r in used if r["site"] == site and start <= r["year"] <= end]
            records = [r for r in local if "buffel" in r["groups"]]

            def cells(points):
                return len({r["cell"] for r in points if r["cell"]})

            rows.append(
                dict(
                    site=site,
                    periodo=f"{start}-{end}",
                    dias_con_datos=len({r["date"] for r in local}),
                    dias_buffel=len({r["date"] for r in records}),
                    celdas_con_datos=cells(local),
                    celdas_buffel=cells(records),
                    registros=len(records),
                    con_celda=sum(bool(r["cell"]) for r in records),
                    dos_dias_mas_activos=sum(
                        n for _, n in Counter(r["date"] for r in records).most_common(2)
                    ),
                )
            )
    save("buffel", rows)


if __name__ == "__main__":
    run()
