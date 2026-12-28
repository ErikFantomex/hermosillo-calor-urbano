"""Generar un visor autónomo desde las tablas agregadas de la segunda fase."""

import csv, json
from pathlib import Path


def main():
    root = Path("results")
    fields = "anual periodos proyecto grupos resumen termica_lista recorridos buffel sensibilidad inventario".split()
    data = {}
    for name in fields:
        with (root / f"bio_{name}.csv").open(encoding="utf-8-sig", newline="") as f:
            data[name] = list(csv.DictReader(f))
    data["mapa"] = json.loads((root / "bio_mapa.json").read_text(encoding="utf8"))
    tpl = Path("templates/naturalista.html").read_text(encoding="utf8")
    script = Path("templates/bio.js").read_text(encoding="utf8")
    assert len(data["inventario"]) == 363 and len(data["recorridos"]) == 4, (
        "Revisar el corte y los textos antes de cambiar los datos"
    )
    body = tpl.replace(
        "__BIOJSON__",
        json.dumps(
            data, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        ).replace("<", r"\u003c"),
    ).replace("/*BIOJS*/", script)
    Path("docs/naturalista.html").write_text(body, encoding="utf8")


if __name__ == "__main__":
    main()
