"""Recupera únicamente datos públicos. El detalle individual se guarda fuera de Git."""

import csv
import json
from pathlib import Path
import time
from collections import Counter
import requests

ROOT = "https://api.inaturalist.org/v1/"
START, END = "2013-01-01", "2026-12-27"
PROJECT = 19389
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "Hermosillo-calor-urbano/2.0 (horaciodot.dev)"})
CACHE = Path("datos/inat")
CACHE.mkdir(exist_ok=True, parents=True)


def get(resource, **params):
    for pause in (2, 10, 30, 60):
        time.sleep(1.2)
        try:
            r = SESSION.get(ROOT + resource, params=params, timeout=75)
            r.raise_for_status()
            return r.json()
        except requests.RequestException as err:
            print(resource, type(err).__name__, flush=True)
            if getattr(err.response, "status_code", None) in (400, 401, 403, 404):
                raise
            time.sleep(pause)
    raise RuntimeError(resource)


def contains(ring, x, y):
    inside = False
    for (a, b), (c, d) in zip(ring, ring[1:]):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a:
            inside = not inside
    return inside


def polygons(g):
    if g["type"] == "Polygon":
        return [g["coordinates"]]
    assert g["type"] == "MultiPolygon"
    return g["coordinates"]


def sites():
    p = get("projects/" + str(PROJECT))["results"][0]
    assert p["place_id"] == 153327 and p["project_type"] == "collection"
    z = get("places/153327")["results"][0]
    johnson = dict(
        type="Feature",
        properties=dict(
            site="johnson",
            nombre=z["name"],
            source=ROOT + "places/153327",
            project_id=PROJECT,
        ),
        geometry=z["geometry_geojson"],
    )
    yanez = next(
        f
        for f in json.loads(Path("data/areas.geojson").read_text(encoding="utf8"))[
            "features"
        ]
        if f["properties"].get("way") == 30003128
    )
    yanez["properties"]["site"] = "yanez"
    f = [johnson, yanez]
    Path("data/sitios_bio.geojson").write_text(
        json.dumps(dict(type="FeatureCollection", features=f), ensure_ascii=False),
        encoding="utf8",
    )
    return f


def extract(o):
    t = o.get("taxon") or {}
    hidden = o.get("obscured") or any(
        o.get(a) in ("obscured", "private") for a in ["geoprivacy", "taxon_geoprivacy"]
    )
    pt = (o.get("geojson") or {}).get("coordinates")
    if hidden or not pt:
        return {"id": o["id"], "skip": "oculta_o_sin_punto"}
    sid = (
        t.get("id")
        if t.get("rank") == "species"
        else t.get("min_species_taxon_id")
        if (t.get("rank_level") or 100) < 10
        else None
    )
    ids = [*t.get("ancestor_ids", []), t.get("id")]
    return dict(
        id=o["id"],
        date=o.get("observed_on"),
        observer=(o.get("user") or {}).get("id"),
        taxon_id=t.get("id"),
        scientific_name=t.get("name"),
        rank=t.get("rank"),
        species_id=sid,
        iconic=t.get("iconic_taxon_name"),
        ancestors=",".join(str(i) for i in dict.fromkeys(ids) if i),
        quality=o["quality_grade"],
        captive=int(bool(o.get("captive"))),
        accuracy=o.get("positional_accuracy"),
        lat=pt[1],
        lon=pt[0],
        license=o.get("license_code"),
    )


def observations(name, params):
    rec = {}
    page = 1
    while True:
        cache = CACHE / f"{name}-{START}-{END}-{page:02}.json"
        if not cache.exists():
            j = get(
                "observations",
                d1=START,
                d2=END,
                per_page=200,
                order_by="id",
                order="asc",
                page=page,
                verifiable="any",
                **params,
            )
            batch = [
                extract(o) if name != "proyecto" else dict(id=o["id"])
                for o in j["results"]
            ]
            cache.write_text(json.dumps([j["total_results"], batch]), encoding="utf8")
        total, batch = json.loads(cache.read_text(encoding="utf8"))
        rec.update({x["id"]: x for x in batch})
        print(name, len(rec), total, flush=True)
        if page * 200 >= total:
            break
        page += 1
    if len(rec) != total:
        raise RuntimeError(
            "Número de IDs distintos incompatible con total, revisar el corte"
        )
    return rec


def main():
    fs = sites()
    project = observations("proyecto", dict(project_id=PROJECT))
    rows = []
    audit = []
    aliases = {}
    for f in fs:
        name = f["properties"]["site"]
        polys = polygons(f["geometry"])
        xx, yy = zip(*(pt for polygon in polys for pt in polygon[0]))
        data = observations(
            name, dict(swlng=min(xx), swlat=min(yy), nelng=max(xx), nelat=max(yy))
        )
        counts = Counter()
        for o in data.values():
            if "skip" in o:
                counts[o["skip"]] += 1
                continue
            if not any(
                contains(r[0], o["lon"], o["lat"])
                and not any(contains(h, o["lon"], o["lat"]) for h in r[1:])
                for r in polys
            ):
                counts["fuera"] += 1
                continue
            if not o["date"] or not START <= o["date"] <= END:
                counts["sin_fecha"] += 1
                continue
            user = o["observer"]
            o["observer"] = aliases.setdefault(user, len(aliases) + 1) if user else ""
            o.update(site=name, in_project=int(o["id"] in project))
            rows.append(o)
        valid = [r for r in rows if r["site"] == name]
        audit.append(
            dict(
                site=name,
                rectangulo=len(data),
                ocultas_o_sin_punto=counts["oculta_o_sin_punto"],
                fuera=counts["fuera"],
                sin_fecha=counts["sin_fecha"],
                dentro=len(valid),
                proyecto_total=len(project) if name == "johnson" else "",
                coinciden_19389=sum(r["in_project"] for r in valid),
                cultivados=sum(r["captive"] for r in valid),
                investigacion=sum(r["quality"] == "research" for r in valid),
            )
        )
    assert len(set(r["id"] for r in rows)) == len(rows)
    for dest, items in [
        ("datos/naturalista.csv", rows),
        ("results/bio_cobertura.csv", audit),
    ]:
        with open(dest, "w", encoding="utf-8-sig", newline="") as file:
            w = csv.DictWriter(file, items[0].keys())
            w.writeheader()
            w.writerows(items)
    print(audit)


if __name__ == "__main__":
    main()
