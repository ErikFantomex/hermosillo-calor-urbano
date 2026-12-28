"""Fase 2 · Cruce espacial descriptivo entre iNaturalist y Landsat.

Ejecutar desde la raíz del repositorio. Lee solo registros públicos ya
filtrados por sitio. No exporta fechas ni coordenadas de los organismos.
"""

import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from affine import Affine
from rasterio.features import geometry_mask
from rasterio.warp import transform

UTM = "+proj=utm +zone=12 +datum=WGS84"
GEO = "+proj=longlat +datum=WGS84"
SCENES = [f"{year}_{month:02d}.npz" for year in range(2013, 2027) for month in [5, 6]]
GEOMETRY = Path("data/sitios_bio.geojson")
OBS = Path("datos/naturalista.csv")
OUTPUT = Path("results")


def project(geom):
    """Project rings and holes of GeoJSON Polygon or MultiPolygon."""
    if geom["type"] not in ("Polygon", "MultiPolygon"):
        raise ValueError("Los sitios requieren polígonos, no puntos.")
    polygons = geom["coordinates"]
    if geom["type"] == "Polygon":
        polygons = [polygons]
    result = []
    for polygon in polygons:
        rings = []
        for ring in polygon:
            x, y = transform(GEO, UTM, *list(zip(*ring))[:2])
            rings.append(list(zip(x, y)))
        result.append(rings)
    return {"type": "MultiPolygon", "coordinates": result}


def block_sum(z):
    h, w = z.shape
    return z.reshape(h // 4, 4, w // 4, 4).sum(axis=(1, 3))


def scene(d):
    """Apply the shared Phase 1 mask in medir.py."""
    red, nir = [d[k] * 0.0000275 - 0.2 for k in ("red", "nir08")]
    dn, cdist = d["lwir11"], d["cdist"]
    ok = (
        ((d["qa_pixel"] & 191) == 0)
        & (d["qa_radsat"] == 0)
        & (cdist >= 100)
        & (cdist <= 24000)
        & (dn > 0)
        & (red > 0)
        & (nir > 0)
        & (d["qa"] <= 500)
    )
    return ok, dn * 0.00341802 - 124.15, (nir - red) / np.maximum(nir + red, 0.00001)


def thermal_grid(folder=None):
    """Return 120 m site statistics and Affine transform of the entire grid."""
    if folder is None:
        folder = Path("datos")
        if (
            not (folder / SCENES[0]).is_file()
            and (Path("../datos") / SCENES[0]).is_file()
        ):
            folder = Path("../datos")
    folder = Path(folder)
    features = json.loads(GEOMETRY.read_text(encoding="utf-8-sig"))["features"]
    with np.load(folder / SCENES[0]) as d:
        m = Affine(*d["affine"])
        shape = d["lwir11"].shape
    if m.a != 30 or m.e != -30 or any(n % 4 for n in shape):
        raise ValueError("La malla de Landsat difiere de la fase 1.")
    sites = {}
    for f in features:
        site = f["properties"]["site"]
        mask = geometry_mask([project(f["geometry"])], shape, m, invert=True)
        if not mask.any() or site in sites:
            raise ValueError("Hace falta una geometría válida por sitio.")
        sites[site] = mask, block_sum(mask), [], []

    for filename in SCENES:
        with np.load(folder / filename) as d:
            if Affine(*d["affine"]) != m:
                raise ValueError(f"Malla incompatible en {filename}")
            valid, temp, ndvi = scene(d)
        for mask, n, temps, greens in sites.values():
            ok = mask & valid
            count = block_sum(ok)
            usable = (count >= 0.8 * n) & (n >= 8) & (ok.sum() >= 0.8 * mask.sum())
            reference = np.median(temp[ok]) if ok.any() else np.nan
            for raster, dest in [(temp - reference, temps), (ndvi, greens)]:
                total = block_sum(np.where(ok, raster, 0))
                dest.append(np.where(usable, total / np.maximum(count, 1), np.nan))

    rows = []
    for site, (_, n, temps, greens) in sites.items():
        t, g = np.array(temps), np.array(greens)
        # The last eight images represent May/June, 2023–2026.
        n_all = np.isfinite(t).sum(axis=0)
        n_recent = np.isfinite(t[-8:]).sum(axis=0)
        for a, b in np.argwhere((n_all >= 24) & (n_recent >= 7)):
            recent = t[-8:, a, b]
            rows.append(
                dict(
                    site=site,
                    row=int(a),
                    col=int(b),
                    pixels=int(n[a, b]),
                    temp_rel=float(np.nanmedian(t[:, a, b])),
                    temp_recent=float(np.nanmedian(recent)),
                    ndvi_recent=float(np.nanmedian(g[-8:, a, b])),
                    hot_recent=float((recent > 0).sum() / n_recent[a, b]),
                    n_all=int(n_all[a, b]),
                    n_recent=int(n_recent[a, b]),
                )
            )
    return rows, m * Affine.scale(4)


def save(name, records, fields=None):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with (OUTPUT / f"bio_termica{name}.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as f:
        writer = csv.DictWriter(f, fieldnames=fields or records[0].keys())
        writer.writeheader()
        writer.writerows(records)


def read_points(m):
    """Map species-grade observations to the same grid; no coordinate export."""
    observations = defaultdict(list)
    seen, names = set(), {}
    with OBS.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["rank"] == "species":
                names[row["species_id"]] = row["scientific_name"]
            if (
                row["quality"] != "research"
                or row["captive"] != "0"
                or not row["species_id"]
            ):
                continue
            key = row["site"], row["id"]
            if key in seen:
                continue
            seen.add(key)
            observations[row["site"]].append(row)

    for records in observations.values():
        xs, ys = transform(
            GEO,
            UTM,
            [float(r["lon"]) for r in records],
            [float(r["lat"]) for r in records],
        )
        for x, y, row in zip(xs, ys, records):
            c, r = ~m * (x, y)
            row["cell"] = int(np.floor(r)), int(np.floor(c))
            row["accuracy_m"] = float(row["accuracy"] or "nan")
            row["edge_m"] = min(r % 1, 1 - r % 1, c % 1, 1 - c % 1) * m.a
            row["name"] = names.get(
                row["species_id"], " ".join(row["scientific_name"].split()[:2])
            )
    return observations


def compare(site, cells, records, thermal, precision, season):
    grid = {(r["row"], r["col"]): r[thermal] for r in cells}
    threshold = np.quantile(list(grid.values()), 0.25)
    cool = {k for k, v in grid.items() if v <= threshold}
    allowed = [r for r in records if 0 < r["accuracy_m"] <= precision]
    if season == "may_jun":
        allowed = [r for r in allowed if r["date"][5:7] in ("05", "06")]
    elif season == "interior":
        allowed = [r for r in allowed if r["accuracy_m"] <= r["edge_m"]]
    eligible = [r for r in allowed if r["cell"] in grid]
    classified = [r for r in eligible if r["cell"] in cool]
    summary = dict(
        site=site,
        thermal=thermal,
        accuracy_m=precision,
        season=season,
        cells=len(cells),
        cool_cells=len(cool),
        q25_C=round(float(threshold), 4),
        research_species_obs=len(records),
        precise_obs=len(allowed),
        matched=len(eligible),
        visited=len({r["cell"] for r in eligible}),
        matched_species=len({r["species_id"] for r in eligible}),
        cool_matched=len(classified),
        cool_visited=len({r["cell"] for r in classified}),
        cool_days=len({r["date"] for r in classified}),
        cool_species=len({r["species_id"] for r in classified}),
    )
    taxa = defaultdict(list)
    output = []
    for r in eligible:
        taxa[r["species_id"]].append(r)
    for taxon_id, obs in taxa.items():
        sub = [r for r in obs if r["cell"] in cool]
        days = len({r["date"] for r in sub})
        if not days:
            continue
        output.append(
            dict(
                site=site,
                taxon_id=taxon_id,
                scientific_name=sub[0]["name"],
                iconic=sub[0]["iconic"],
                cool_days=days,
                cool_cells=len({r["cell"] for r in sub}),
                cool_obs=len(sub),
                total_obs=len(obs),
                total_days=len({r["date"] for r in obs}),
            )
        )
    summary["repeated_species"] = sum(r["cool_days"] >= 2 for r in output)
    output.sort(key=lambda x: (-x["cool_days"], -x["cool_cells"], x["scientific_name"]))
    return summary, output


def tables(rows, m):
    obs = read_points(m)
    summary, species = [], []
    for site in sorted({r["site"] for r in rows}):
        cells = [r for r in rows if r["site"] == site]
        for analysis in [
            ("temp_rel", 30, "all"),
            ("temp_rel", 15, "all"),
            ("temp_rel", 60, "all"),
            ("temp_recent", 30, "all"),
            ("temp_rel", 30, "may_jun"),
            ("temp_rel", 30, "interior"),
        ]:
            agg, taxa = compare(site, cells, obs[site], *analysis)
            summary.append(agg)
            if analysis == ("temp_rel", 30, "all"):
                species.extend(taxa)
                print(agg)
    save("", summary)
    project_summary, project_species = compare(
        "19389",
        [c for c in rows if c["site"] == "johnson"],
        [r for r in obs["johnson"] if r["in_project"] == "1"],
        "temp_rel",
        30,
        "all",
    )
    save("_proyecto", [project_summary])
    save("_proyecto_lista", project_species)
    save("_lista", species)
    save(
        "_especies",
        [r for r in species if r["cool_days"] >= 2],
        [
            "site",
            "taxon_id",
            "scientific_name",
            "iconic",
            "cool_days",
            "cool_cells",
            "cool_obs",
            "total_obs",
            "total_days",
        ],
    )


def run():
    rows, m = thermal_grid()
    save("_celdas", rows)
    tables(rows, m)


if __name__ == "__main__":
    run()
