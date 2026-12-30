# Can trees cool Hermosillo?

[Español](README.md) · [View the project on horaciodot.dev](https://horaciodot.dev/calor-y-biodiversidad-en-hermosillo/#en)

**Horacio Araiza · Independent research · Hermosillo, Sonora, Mexico · 2013–2026**

[Explore urban heat](https://erikfantomex.github.io/hermosillo-calor-urbano/en/) · [Explore biodiversity](https://erikfantomex.github.io/hermosillo-calor-urbano/en/naturalista.html) · [Watch the films and reels](https://erikfantomex.github.io/hermosillo-calor-urbano/en/difusion/)

Where would you check for missing shade in a desert city? I used 28 Landsat scenes to map persistent surface heat, compared vegetation and temperature in seven areas associated with Caminantes del Desierto, and combined the maps with community observations from iNaturalist Mexico. The two interactive dashboards let readers examine the evidence and plan field visits.

## What the analysis found

| Question | Result | Interpretation |
| --- | --- | --- |
| Did Yáñez Cemetery cool relative to its surroundings? | Its surface averaged **2.35 °C warmer** in both 2013–2018 and 2020–2026. Its relative greenness (NDVI) increased by 0.031. | The gap changed by −0.24 °C using ten matched references instead. Reference choice matters, and intervention dates are incomplete. |
| Where did the gap narrow most? | Near Camellón Botánico, the gap narrowed by 0.26 °C. | The exploratory interval includes zero. Neighboring surfaces also contribute to the measurement. |
| Where should a team check for shade? | **180 of 1,499** urban cells met the heat and vegetation criteria. Eight of 24 screened cells met the street criteria. | These are [proposed field visits](results/visitas.csv). Local access, shade and planting space still require verification. |
| What did people observe at Cerro Johnson and Yáñez Cemetery? | Of 3,452 records inside the boundaries, 1,959 qualified for the inventory. The sites shared 39 of **363 distinct species**. | Counts depend on who visited, how often and when. At Yáñez, the raw difference of 41 species between three-year periods fell to about four after standardizing effort. |
| Which species occurred in the coolest cells? | Across all months, observers recorded 34 species in the coolest quarter of Johnson and seven in the coolest quarter of Yáñez. | None of the qualifying observations there occurred in May or June, the months of the satellite scenes. Thermal refuge use remains an open question. |

**Scope.** Satellite surface temperature cannot tell us how comfortable it feels to walk under a tree. The study cannot isolate how much cooling tree planting caused.

## Technical approach

- **Spatial data engineering.** Python, Rasterio, NumPy and SciPy handle quality masks, reprojection and site comparisons. A 300 m city grid supports street screening. A separate 120 m grid supports the within-site biodiversity analysis.
- **Model evaluation.** A scikit-learn random forest estimates relative surface temperature from greenness and built-up fraction. In five-fold cross-validation with 3 km spatial blocks, [mean absolute error](results/modelo.json) was **0.93 °C**, compared with **1.32 °C** for the training median. Field priorities use transparent screening rules independent of model predictions.
- **Ecological analysis.** Species-level deduplication, observer-day rarefaction by calendar month, sensitivity checks on location accuracy, and comparison with iNaturalist collection 19389 address sampling bias.
- **Delivery.** Interactive HTML and JavaScript dashboards, CSV and GeoJSON exports, two short films and eleven reels. English captions accompany the Spanish videos. The public data exclude observer identities and individual observation coordinates.

| Review the work | Files |
| --- | --- |
| Methods | [Thermal analysis](research/en/metodo.md) · [Biodiversity data and replication](research/en/naturalista.md) · [Sampling effort](research/en/tendencias.md) · [Spatial overlay](research/en/cruce.md) |
| Maps and data | [Urban grid](results/cuadricula.geojson) · [Street screening](results/recorridos.csv) · [Species inventory](results/bio_inventario.csv) · [Biodiversity grid](results/bio_cuadricula.geojson) |
| Implementation | [Analysis scripts](src/) · [Site geometry](data/) · [Snapshot checks](tests/) · [Published site](docs/) |

## Run the published site

From the repository root, serve the checked-in files with Python or use the unprivileged Nginx image via Docker Compose v2.

~~~sh
python -m http.server 8080 --bind 127.0.0.1 --directory docs
~~~

~~~sh
docker compose up --build web
~~~

Open [the English dashboard](http://localhost:8080/en/). Stop with Ctrl+C. For Docker, run `docker compose down` afterwards.

## Verify and reproduce

The published site under `docs/` is a frozen release. The original scripts in `src/` and `video/` generate an earlier Spanish presentation. **Run regeneration commands in a separate working copy** to avoid replacing published files. The following standard-library checks read the supplied snapshot without downloading inputs or regenerating pages.

~~~sh
python tests/check.py
python tests/check_bio.py
~~~

The analysis image builds the earlier reports inside Docker and checks the snapshot.

~~~sh
docker compose --profile analysis build analysis
~~~

To recalculate the thermal analysis from external sources, use a fresh copy and an activated Python 3.12 virtual environment. Internet access is required. Confirm that all 28 scene files are present in `datos/` after the first step. Rerunning `serie.py` resumes missing downloads.

~~~sh
python -m pip install -r requirements.txt
python src/serie.py
python src/urbano.py
python src/medir.py
python src/evaluar.py
python src/contraste.py
python src/calles.py
python src/campo.py
python tests/check.py
~~~

Follow the [phase 2 instructions](research/en/naturalista.md) for iNaturalist data. To use Docker, replace `python` in script commands with `docker compose run --rm analysis python`. The service mounts `datos/`, `results/` and `docs/` from the working copy. Catalogs, identifications and street data can change. Checks target the **December 27, 2026** snapshot. Review all interpretations and media before releasing a new one.

## Sources and acknowledgments

- [USGS Landsat Collection 2 Level-2](https://www.usgs.gov/landsat-missions/landsat-collection-2-surface-temperature) via [Microsoft Planetary Computer](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2). See [scene identifiers](results/observaciones.csv).
- [ESA WorldCover 2021 v200](https://doi.org/10.5281/zenodo.7254221), CC BY 4.0, aggregated into built-up fractions. Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.
- [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Street data guide field visits.
- [Caminantes del Desierto](https://caminantesdeldesierto.org/) documents its local activities. This independent study implies no endorsement by the organization. Public event notices and cumulative counts cover different activities.
- Thanks to the people who contributed and identified observations on [Naturalista / iNaturalist](https://www.inaturalist.org/projects/19389). Automatic inclusion in the collection does not establish affiliation.

## Maintain the English edition

To rebuild the bilingual pages from the Spanish release, run `python tools/english.py` with Python 3.11 or newer. Keep the translated campaign art and timed captions in `docs/en/` alongside the translation tables in `tools/`. Run `python tests/english.py` with Node.js installed to check local links, script syntax, media paths, captions and cue timing. Both languages use the same original MP4 files.
