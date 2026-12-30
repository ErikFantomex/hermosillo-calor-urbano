# Phase 2 · Data sources and reproduction

[Biodiversity dashboard](https://erikfantomex.github.io/hermosillo-calor-urbano/en/naturalista.html) · [Effort and richness](tendencias.md) · [Thermal overlay](cruce.md) · [Landsat series](metodo.md) · [Español](../naturalista.md)

## Snapshot coverage

Thanks to everyone who observed and identified organisms on [Naturalista Mexico](https://mexico.inaturalist.org/). We queried the [public iNaturalist API](https://api.inaturalist.org/v1/docs/) by observation date from January 1, 2013 through December 27, 2026. Identifications and public coordinates can change. The final year is incomplete. The primary comparison uses 2020–2022 and 2023–2025.

Caminantes del Desierto describes its work at [Cerro Johnson](https://caminantesdeldesierto.org/cerro-johnson), [BioDesierto](https://caminantesdeldesierto.org/biodesierto) and [Bosque Memorial Yáñez](https://caminantesdeldesierto.org/bmy). [Project 19389](https://www.inaturalist.org/projects/area-natural-protegida-parque-central-cerro-johnson) is an [automatic collection](https://help.inaturalist.org/en/support/solutions/articles/151000170794-what-are-projects-) based on [place 153327](https://api.inaturalist.org/v1/places/153327). We matched observation IDs in the collection to those inside the polygon without inferring any observer’s affiliation. The Yáñez boundary uses [way 30003128, version 8](https://www.openstreetmap.org/way/30003128), © OpenStreetMap contributors, ODbL. The Johnson polygon comes from iNaturalist. Its status as a legal boundary for the protected area has not been verified.

| Location and quality filters | Johnson | Yáñez |
| --- | ---: | ---: |
| Within bounding box and date range, all quality grades | 3,330 | 520 |
| Protected location or missing point | 4 | 1 |
| Outside the polygon | 338 | 55 |
| Inside before quality filtering | 2,988 | 464 |
| Captive or cultivated | 41 | 72 |
| Research grade at any taxonomic rank | 1,669 | 294 |
| Wild, research grade, identified to species or below | 1,665 | 294 |

The last three rows describe subsets. The 2,633 collection observations are among the 2,988 Johnson records. Raw API counts and filtered richness use different populations. We grouped subspecies and varieties by species ID. Johnson had 332 species, of which 312 also appeared in the collection. Yáñez had 70 species, 39 shared with Johnson. Cultivated plants remain in the coverage audit and are excluded from the wild inventory. This inventory cannot estimate survival of planted trees.

[Coverage audit](../../results/bio_cobertura.csv) · [Summary by population](../../results/bio_resumen.csv) · [Inventory](../../results/bio_inventario.csv) · [Collection subset](../../results/bio_proyecto.csv)

## Checks and limitations

- **Sampling effort.** Standardized richness uses the exact hypergeometric expectation. To test sensitivity, we drew 5,000 pairs of subsamples without replacement, balancing calendar months within each three-year period, with seed 20261227. Percentiles of the differences reflect variation in the selection of available observer-days. They omit unvisited days, observer expertise, targeted searches, rainfall and differences in detectability. The range includes zero in all three populations.
- **Potential pollinators.** The denominator includes observer-days with an eligible identification of any organism. We cannot assume that every observer looked for flowers. The broad-billed hummingbird at Yáñez was identified as *Cynanthus latirostris*. A photo of an individual cannot establish pollination.
- **[Buffelgrass](../../results/bio_buffel.csv).** Days count distinct dates, while observer-days count people per date. Spatial counts require a reported accuracy radius above zero and at most 30 m, and a usable thermal cell. The unequal periods describe the 2024 episode. Of 96 eligible Johnson records, 75 belonged to the collection. Of 77 records inside the polygon during 2024, only 20 qualified for grid placement. Cells with reports cannot measure invaded area.
- **Thermal overlay.** Each anomaly uses the site’s own median for that date. We avoid comparing absolute temperatures between sites. The first study’s meeting point at Johnson represents a different area. Using [the collection alone](../../results/bio_termica_proyecto_lista.csv) yielded the same 34 species in Johnson’s coolest cells. Observations span all months, independently of satellite overpass times.
- **Field priorities.** We required at least six positive anomalies in the eight recent scenes, a positive median anomaly in the site’s hottest quartile and NDVI below the site’s median across cells. From 15 candidates at Johnson and four at Yáñez, we selected up to three per site in descending order of excess heat. Each cell had to contain all 16 pixel centers within the site and be at least 240 m from other selections. Missing observations do not affect priority. We report ranges of distinct observation dates within 180 m of each center from 2023 through the cutoff, accepting `research` and `needs_id` records without a cultivation flag and with positive accuracy radii up to 30 m. Centers are planning references only. The criteria do not assess feasibility, rights of access or safety.
- **Proposed fieldwork.** Start with J1 and Y1. Pair each point with a cooler sector at the same site with comparable land use. Repeat surveys in May–June and after rain with comparable teams, start times and duration. Document visits without detections, flower availability, flower visits, buffelgrass cover, shade, substrate, moisture and irrigation. Verify disturbance before proposing desert restoration. Follow local access rules and use permitted routes.

## Running the analysis

The released dashboard requires only a browser. To check the supplied aggregates without changing files, run `python tests/check_bio.py` from the repository root.

The following commands reconstruct and test the **earlier Spanish viewer** from the aggregates using Python 3.12. Use a separate copy because the first command overwrites `docs/naturalista.html`. The optional Node.js test uses only built-in modules and targets that earlier viewer.

~~~sh
python src/bio_informe.py
python tests/check_bio.py
node tests/visor_bio.cjs
~~~

To query the sources again, work in a clean copy. Install the dependencies in `requirements.txt`. If the 28 thermal scenes are missing from `datos/`, obtain them with `python src/serie.py`. The original scenes in `../datos/` can also be reused if available. This phase does not require WorldCover. The downloader pauses between requests, reuses local pages and needs no account credentials.

~~~sh
python src/naturalista.py
python src/bio_tendencias.py
python src/bio_termica.py
python src/bio_control.py
python src/bio_prioridad.py
python src/bio_informe.py
python tests/check_bio.py
~~~

For Docker, see the `analysis` service in the [English README](../../README.en.md). Use a fresh working directory for each snapshot to keep caches separate. Report text and checks refer to this specific snapshot. Review interpretations and checks before publishing updated results.

Record linkage and observer-day calculations process identifiers locally. The local CSV uses observer codes. The API cache contains public identifiers and open locations. Keep it private. The release distributes only aggregate tables, polygons, field cell centers and derived maps. It excludes photos, observer names, individual organism locations and raw extracts. Contributors retain their rights to their observations.
