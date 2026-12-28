import json, csv
from pathlib import Path

out = Path("results")


def data(n):
    return list(csv.DictReader((out / (n + ".csv")).open(encoding="utf-8-sig")))


a = [r for r in data("anual") if r["sitio"] == "Yáñez"]
s = data("comparacion")
q = data("cuadricula")
r = [x for x in data("recorridos") if x["revisar"] == "1"]
assert [len(x) for x in [a, s, q, r]] == [14, 7, 1499, 8]
assert all(float(x["persistencia"]) >= 0.75 and int(x["vias"]) >= 2 for x in r)
assert len(json.loads((out / "cuadricula.geojson").read_text())["features"]) == len(q)
assert sum(bool(z["brecha"]) for z in data("observaciones")) == 188
h = (
    Path("templates/informe.html")
    .read_text(encoding="utf8")
    .replace(
        "DATASET", json.dumps([a, s, q, r], ensure_ascii=False).replace("</", "<\\/")
    )
)
(Path("docs/index.html")).write_text(h, encoding="utf8")
with (out / "visitas.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "zona",
            "referencias",
            "lat",
            "lon",
            "exceso_C",
            "fecha",
            "hora",
            "peatones_15min",
            "sombra_pct",
            "ancho_m",
            "agua",
            "obstaculos",
            "responsable",
            "notas",
        ]
    )
    for z in r:
        w.writerow(
            [z[k] for k in ["id", "calles", "lat", "lon", "anomalia"]] + [""] * 9
        )
print("OK")
