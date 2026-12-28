"""Cerro Johnson y Panteón Yáñez: detecciones, riqueza comparable y esfuerzo.

Uso desde la raíz del repositorio: python src/bio_tendencias.py
El archivo de entrada ya excluye ubicaciones ocultas o exteriores a los sitios.
No se exportan coordenadas, identificadores de personas ni fechas individuales.
"""

import csv
import math
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path


SITES = ("johnson", "yanez")
# Dos perspectivas distintas. 2019 es transición en Yáñez, no un cambio común
# a todo el ecosistema. Los trienios recientes dejan fuera el año de corte.
PAIRS = (
    ((2013, 2018), (2020, 2026)),
    ((2020, 2022), (2023, 2025)),
)
TAXA = {
    "abejas": "630955",  # Anthophila (epifamilia)
    "mariposas": "47224",  # Papilionoidea
    "sirfidos": "49995",  # Syrphidae
    "colibries": "5562",  # Trochilidae
    "buffel": "199408",  # Cenchrus ciliaris, incl. Pennisetum ciliare
}
POTENTIAL = tuple(k for k in TAXA if k != "buffel")


def prepare(rows):
    """Marca la calidad y los grupos, conservando solo una fila por ID y sitio."""
    unique = {}
    for raw in rows:
        r = raw.copy()
        day = date.fromisoformat(r["date"])
        if not date(2013, 1, 1) <= day <= date(2026, 12, 27):
            continue
        if r["site"] not in SITES:
            raise ValueError("Código de sitio desconocido")
        r["year"], r["month"] = day.year, day.month
        r["unit"] = (r["observer"], r["date"])
        r["wild"] = r["captive"] == "0"
        r["use"] = (
            r["wild"]
            and r["quality"] == "research"
            and r["species_id"] not in {"", "0", "None", "nan", "null"}
        )
        if r["use"] and not r["observer"]:
            raise ValueError("Falta el identificador anónimo para medir esfuerzo")
        ancestors = set(r["ancestors"].split(",")) | {r["taxon_id"], r["species_id"]}
        r["groups"] = {k for k, t in TAXA.items() if t in ancestors}
        if r["groups"].intersection(POTENTIAL):
            r["groups"].add("potenciales")
        key = r["site"], r["id"]
        if key in unique and unique[key] != r:
            raise ValueError("Registro duplicado con datos diferentes")
        unique[key] = r
    return list(unique.values())


def strata(rows, by_species=False):
    """Mes del año → unidad de esfuerzo → conjunto de especies detectadas."""
    units = defaultdict(lambda: defaultdict(set))
    for r in rows:
        if r["use"]:
            unit = r["unit"]
            if by_species:
                unit = (unit, r["species_id"])
            units[r["month"]][unit].add(r["species_id"])
    return units


def rarefy(side, draws):
    """Riqueza esperada exacta por muestreo hipergeométrico sin reemplazo."""
    miss = defaultdict(lambda: 1.0)
    for month, draw in draws.items():
        if not draw:
            continue
        population = side[month]
        total = len(population)
        ways = math.comb(total, draw)
        counts = Counter(sp for observed in population.values() for sp in observed)
        for sp, hits in counts.items():
            miss[sp] *= math.comb(total - hits, draw) / ways
    return round(sum(1 - x for x in miss.values()), 2) if miss else ""


def compare(left, right, by_species=False):
    sides = [strata(x, by_species) for x in (left, right)]
    draws = {m: min(len(s[m]) for s in sides) for m in range(1, 13)}
    return draws, [rarefy(s, draws) for s in sides]


def count(rows):
    return len({r["unit"] for r in rows})


def metrics(rows):
    main = [r for r in rows if r["use"]]
    n_days = count(main)
    n_person = len({r["observer"] for r in main})

    def nonempty(value):
        return value if n_days else ""

    result = {
        "registros": len(rows),
        "registros_elegibles": len(main),
        "jornadas": n_days,
        "personas": n_person,
        "meses_del_anio": len({r["month"] for r in main}),
        "incidencias": len({(r["unit"], r["species_id"]) for r in main}),
        "riqueza": nonempty(len({r["species_id"] for r in main})),
    }
    for group in ("potenciales", "buffel"):
        hits = [r for r in main if group in r["groups"]]
        result[group + "_registros"] = nonempty(len(hits))
        result[group + "_jornadas"] = nonempty(count(hits))
        result[group + "_especies"] = nonempty(len({r["species_id"] for r in hits}))
        result[group + "_pct_jornadas"] = (
            round(100 * count(hits) / n_days, 2) if n_days else ""
        )
    return result


def groups(rows):
    for group in (*TAXA, "potenciales"):
        linked = [r for r in rows if group in r["groups"]]
        main = [r for r in linked if r["use"]]
        years = sorted({r["year"] for r in main})
        pending = [r for r in linked if r["wild"] and r["quality"] == "needs_id"]
        pending_years = sorted({r["year"] for r in pending})
        yield dict(
            grupo=group,
            registros_elegibles=len(main),
            jornadas=count(main),
            especies=len({r["species_id"] for r in main}),
            personas=len({r["observer"] for r in main}),
            anios_con_deteccion=" ".join(map(str, years)),
            adicionales_por_confirmar=len(pending),
            anios_por_confirmar=" ".join(map(str, pending_years)),
            registros_dos_fechas_mas_activas=sum(
                n for _, n in Counter(r["date"] for r in main).most_common(2)
            ),
        )


def report(rows):
    annual, periods, detailed, summary, project = [], [], [], [], []
    for site in SITES:
        local = [r for r in rows if r["site"] == site]
        if not local:
            raise ValueError("Falta uno de los polígonos del estudio")
        summary.append(dict(site=site, universo="poligono", **metrics(local)))
        for y in range(2013, 2027):
            subset = [r for r in local if r["year"] == y]
            annual.append(dict(site=site, anio=y, **metrics(subset)))
        sets = {"2013-2026": local}
        for pair in PAIRS:
            samples = [[r for r in local if a <= r["year"] <= b] for a, b in pair]
            for (a, b), sample in zip(pair, samples):
                sets[f"{a}-{b}"] = sample
            periods.extend(paired_rows(site, pair, samples))
        for label, sample in sets.items():
            for detail in groups(sample):
                detailed.append(dict(site=site, periodo=label, **detail))
        if site == "johnson":
            subset = [r for r in local if r["in_project"] == "1"]
            for detail in groups(subset):
                detailed.append(dict(site="19389", periodo="2013-2026", **detail))
            summary.append(dict(site=site, universo="19389", **metrics(subset)))
            for pair in PAIRS:
                samples = [[r for r in subset if a <= r["year"] <= b] for a, b in pair]
                project.extend(paired_rows(site, pair, samples))
    return {
        "bio_anual": annual,
        "bio_periodos": periods,
        "bio_grupos": detailed,
        "bio_resumen": summary,
        "bio_proyecto": project,
    }


def paired_rows(site, pair, samples):
    draws, richness = compare(*samples)
    draws2, richness2 = compare(*samples, by_species=True)
    for index, (a, b) in enumerate(pair):
        yield dict(
            site=site,
            periodo=f"{a}-{b}",
            **metrics(samples[index]),
            meses_comunes=sum(v > 0 for v in draws.values()),
            jornadas_iguales=sum(draws.values()),
            riqueza_por_jornadas=richness[index],
            incidencias_iguales=sum(draws2.values()),
            riqueza_por_incidencias=richness2[index],
        )


def main():
    with Path("datos/naturalista.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = prepare(csv.DictReader(f))
    out = Path("results")
    out.mkdir(exist_ok=True)
    for name, lines in report(rows).items():
        with (out / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=lines[0])
            writer.writeheader()
            writer.writerows(lines)
        print(name, len(lines))


if __name__ == "__main__":
    main()
