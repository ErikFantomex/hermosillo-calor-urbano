"""Verifica los agregados públicos sin leer ubicaciones de observación."""

import csv, json
from pathlib import Path


def read(n):
    with Path("results", f"bio_{n}.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert not (
        {"observer", "user", "login", "latitude", "longitude", "date"} & rows[0].keys()
    )
    return rows


summary = read("resumen")
coverage = read("cobertura")
annual = read("anual")
taxa = read("inventario")
cold = read("termica_lista")
thresholds = read("termica")
groups = read("grupos")
assert len(taxa) == len({r["taxon_id"] for r in taxa}) == 363
assert len(annual) == 28
assert sum(int(t["johnson"]) > 0 and int(t["yanez"]) > 0 for t in taxa) == 39
assert all(int(t["proyecto_19389"]) <= int(t["johnson"]) for t in taxa)
for r in coverage:
    assert int(r["rectangulo"]) == sum(
        int(r[k]) for k in ["dentro", "ocultas_o_sin_punto", "fuera", "sin_fecha"]
    )
    assert sum(int(x["registros"]) for x in annual if x["site"] == r["site"]) == int(
        r["dentro"]
    )
for name, n, species in [
    ("johnson", 1665, 332),
    ("yanez", 294, 70),
    ("proyecto_19389", 1467, 312),
]:
    assert sum(int(t[name]) for t in taxa) == n
    assert sum(int(t[name]) > 0 for t in taxa) == species
    index = name.replace("proyecto_", "")
    stats = next(
        x
        for x in summary
        if (x["universo"] if x["universo"] == "19389" else x["site"]) == index
    )
    assert int(stats["registros_elegibles"]) == n and int(stats["riqueza"]) == species
    count = sum(int(x[name]) for x in taxa if x["polinizador_potencial"] == "1")
    assert int(stats["potenciales_registros"]) == count
    assert int(stats["buffel_registros"]) == sum(
        int(x[name]) for x in taxa if x["taxon_id"] == "199408"
    )
    if name == "proyecto_19389":
        continue
    t = next(
        r
        for r in thresholds
        if r["site"] == name
        and r["accuracy_m"] == "30"
        and r["season"] == "all"
        and r["thermal"] == "temp_rel"
    )
    subset = [r for r in cold if r["site"] == name]
    assert len(subset) == int(t["cool_species"])
    assert sum(int(x["cool_obs"]) for x in subset) == int(t["cool_matched"])
    assert sum(int(x["cool_days"]) >= 2 for x in subset) == int(t["repeated_species"])
    assert all(
        int(x["cool_matched"]) == 0 for x in thresholds if x["season"] == "may_jun"
    )
geo = json.loads(Path("results/bio_cuadricula.geojson").read_text())["features"]
assert len(geo) == 108
assert {r["properties"]["code"] for r in geo if r["properties"]["code"]} == {
    "J1",
    "J2",
    "J3",
    "Y1",
}
assert all(int(r["tomas_calidas"]) == 8 for r in read("recorridos"))
assert sum(int(r["registros"]) for r in read("buffel")) == 96
assert len(read("sensibilidad")) == 3
assert read("termica_proyecto")[0]["cool_matched"] == "59"
assert {x["taxon_id"] for x in read("termica_proyecto_lista")} == {
    x["taxon_id"] for x in cold if x["site"] == "johnson"
}
assert "naturalista.html" in Path("docs/index.html").read_text(encoding="utf8")
html = Path("docs/naturalista.html").read_text(encoding="utf8")
assert all(
    s not in html
    for s in ["__BIOJSON__", "/*BIOJS*/", '"observer":', '"ancestors":', '"accuracy":']
)
print("Fase 2 verificada · 363 especies, 108 celdas, 4 recorridos")
