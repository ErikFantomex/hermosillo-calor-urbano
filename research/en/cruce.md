# Which species did observers record in cooler areas?

[English overview](../../README.en.md) · [Biodiversity dashboard](https://erikfantomex.github.io/hermosillo-calor-urbano/en/naturalista.html) · [Español](../cruce.md)

We overlaid observations from all months with each site’s **land surface temperature** pattern across 28 satellite scenes from May and June. None of the observations that passed the filters and fell in the coolest cells occurred in either month. This spatial comparison cannot establish whether species sought refuge from the heat or contributed to cooling.

| Measure | Cerro Johnson | Yáñez Cemetery |
| --- | ---: | ---: |
| Usable 120 m cells | 91 | 17 |
| Cells in the coolest quartile | 23 | 5 |
| Upper temperature anomaly threshold for that quartile | −0.98 °C | −0.64 °C |
| Research-grade records of wild organisms identified to species or below | 1,665 | 294 |
| With reported positional uncertainty above zero and at most 30 m | 639 | 51 |
| Matched to a usable thermal cell | 634 | 46 |
| Records in the coolest cells | 59 | 8 |
| Coolest cells with at least one accepted record | 12 | 2 |
| Species in those cells | 34 | 7 |
| Species recorded there on two or more dates | 8 | 1 |

In the coolest cells at Johnson, observers documented *Cylindropuntia thurberi* on four dates and *Bursera laxiflora*, *Stenocereus thurberi* and buffelgrass (*Cenchrus ciliaris*) on three dates each. At Yáñez, only *Parkinsonia praecox* appeared on two dates in these cells. The counts include observations throughout the study period. They cannot distinguish unique individuals, planted trees or surviving specimens.

## Calculation and sensitivity

1. Apply the [phase 1 quality masks](metodo.md) to the original image extracts using the [site polygons](../../data/sitios_bio.geojson). These geometries replace point-based approximations from phase 1 where applicable. For each scene, subtract the median temperature of all valid pixels in the site from the mean temperature of the part of each cell within the site. Require at least 80% valid data both for the site and for that part of the cell.
2. Each cell groups 4 × 4 pixels of 30 m in UTM zone 12N. Require at least eight pixel centers within the polygon, 24 valid thermal observations out of 28, and seven of the eight most recent. Take the median of each cell’s valid anomalies. The coolest cells have a median anomaly at or below the site’s 25th percentile, using linear interpolation. A cell that is cool relative to its site can still be very hot in absolute terms.
3. Use public iNaturalist points inside the site. Exclude obscured locations and captive or cultivated organisms. Keep only research-grade records, group subspecies by species ID, and remove duplicates by observation ID. Assign points to their actual cells without borrowing values from neighboring cells. Keep individual species locations private.
4. A 15 m accuracy threshold leaves 30 species in the coolest cells at Johnson and six at Yáñez. A 60 m threshold yields 35 and seven. Requiring the full accuracy circle of at most 30 m to fit within its cell yields 30 and five. Restricting the temperature map to 2023–2026 while retaining all observation years yields 32 and seven. Sparse coverage calls for equal sampling effort in warm and cool areas during May and June.

## Data products

- [Summary and sensitivity tests](../../results/bio_termica.csv). The main row per site uses `temp_rel`, 30 m and `all`. The `interior` option checks the accuracy radius against the cell boundary. Days count unique observation dates.
- [All species detected in the coolest quartile](../../results/bio_termica_lista.csv) and [species recorded on at least two dates](../../results/bio_termica_especies.csv). The fields `total_obs` and `total_days` cover all usable cells at the site under the same filters. The `taxon_id` field identifies the species on [iNaturalist](https://www.inaturalist.org/).
- [Thermal cells](../../results/bio_termica_celdas.csv). The 120 m grid uses zero-based `row` and `col` indices with the upper-left origin at 488865 E, 3231855 N (EPSG:32612). The field `temp_rel` covers 2013–2026. The fields `temp_recent` and `ndvi_recent` summarize eight scenes from 2023–2026. The field `hot_recent` is the fraction of valid recent scenes above the site’s median surface temperature.

Run `python src/bio_termica.py` from the repository root after preparing the [local iNaturalist table](naturalista.md) and the 28 Landsat NPZ files. This spatial overlay requires no observer identifiers.
