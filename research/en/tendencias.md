# Interpreting the iNaturalist records

[English overview](../../README.en.md) · [Data and replication](naturalista.md) · [Español](../tendencias.md)

We assigned public points to site polygons and checked inclusion in the Cerro Johnson collection separately. Any visitor can contribute an observation. A record alone cannot establish whether Caminantes del Desierto organized a visit.

Run `python src/bio_tendencias.py` after the local extraction to rebuild the summary tables. They exclude individual coordinates and observer identities.

[The summary table](../../results/bio_resumen.csv) reports both polygons and the subset linked to [project 19389](https://www.inaturalist.org/projects/19389). Adding these three rows would double-count records. [The collection table](../../results/bio_proyecto.csv) repeats the period comparisons for the collection alone.

## Species richness and observation effort

- The primary sample requires research grade, no captive or cultivated flag, and identification to species or below. We aggregate records to the species level. [iNaturalist quality controls](https://help.inaturalist.org/en/support/solutions/articles/151000169936) cannot replace ecological sampling. Excluding cultivated specimens prevents use of these counts as a planted-tree census.
- One observer-day means one person at one site on one date, regardless of how many photos they took. One incidence means one distinct species per observer-day. Richness counts distinct species across all groups, collapsing subspecies into the parent species.
- [Annual counts](../../results/bio_anual.csv) distinguish years without an eligible sample (blank richness) from sampled days without a detection of a given group (zero). [Period comparisons](../../results/bio_periodos.csv) cover 2013–2018 versus 2020–2026, excluding the 2019 transition at Yáñez, and two complete three-year periods, 2020–2022 versus 2023–2025. The dates do not represent a common intervention at both sites. The 2026 cutoff is December 27.
- For each site and pair of periods, use the smaller of the two observer-day totals for each calendar month. Omit months with data from just one period. Summing the monthly quotas gives `jornadas_iguales`. Very few shared months or observer-days limit interpretation to that small sample.

Rarefaction estimates the **expected** number of species when sampling the monthly quota of observer-days without replacement. For a species detected on *f* out of *N* observer-days, the probability of missing it in *m* random draws is C(N−f, m) / C(N, m). Multiply the monthly probabilities of missing the species. Subtract the product from one to obtain its detection probability. Sum these probabilities over all species. Omit months with no quota. The result can be fractional and stays blank when the periods have no sampled months in common.

The incidence sensitivity check repeats the calculation using species–observer-day pairs to examine how long species lists affect results. Interpret differences within each site and pair of periods. Visits can vary in duration, route, observer expertise, camera equipment and rainfall. Equal sample sizes leave species-specific detection probabilities unknown. The evidence describes recorded richness. It cannot establish true richness or attribute a change to reforestation.

## Potential pollinators and buffelgrass

[Group counts](../../results/bio_grupos.csv) use the taxon ID or its ancestors. We included four groups of potential flower visitors, namely [bees](https://www.inaturalist.org/taxa/630955), [butterflies in Papilionoidea](https://www.inaturalist.org/taxa/47224), [hoverflies](https://www.inaturalist.org/taxa/49995) and [hummingbirds](https://www.inaturalist.org/taxa/5562). The `potenciales` row combines these groups. A day with detections from two groups counts once in the combined measure for that observer. This list covers only some pollinators. A photo alone cannot establish flower visitation, pollen transfer, colonization or recovery.

[Buffelgrass (*Cenchrus ciliaris*)](https://www.inaturalist.org/taxa/199408) has taxon ID 199408. iNaturalist returns the same ID for its synonym *Pennisetum ciliare*. Presence records cannot measure cover or density. Evaluating control efforts would require fixed transects before and after removal, untreated reference points and comparable visits after rain.

The percentage of observer-days with a detection divides observer-days with at least one eligible record of that group by all observer-days with eligible records for that site and period. These proportions describe reporting frequency. They cannot measure occupancy or abundance. Wild observations awaiting identification appear separately and do not increase the primary sample.

To assess sampling concentration, `registros_dos_fechas_mas_activas` sums all observers’ eligible records on the two most active dates for each group and period. At Cerro Johnson, 71 of 96 eligible buffelgrass records came from just two dates in July 2024. One pending record from 2026 needs confirmation before it qualifies as research grade.
