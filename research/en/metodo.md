# Thermal analysis of Hermosillo

[English overview](../../README.en.md) · [Urban heat dashboard](https://erikfantomex.github.io/hermosillo-calor-urbano/en/) · [Español](../metodo.md)

## Scene selection and processing

The study covers 900 km² centered near 29.08° N, 110.96° W. For each year from 2013 to 2026, we selected one Landsat L2SP Tier 1 scene for May and one for June, using path 035, row 040, days 1–30 and the lowest scene-wide cloud cover. When the May 28, 2022 scene failed to load, we used the next candidate, May 20. These measurements represent two dry-season days per year. We made no adjustments for rain, wind, humidity, time of acquisition or sensor differences.

- Surface temperature in °C = `ST_B10 × 0.00341802 − 124.15`.
- Red and near-infrared reflectance = digital value × 0.0000275 − 0.2.
- Normalized Difference Vegetation Index (NDVI) = (near-infrared − red) / (near-infrared + red).

We excluded pixels with any of bits 0–5 or 7 set in `QA_PIXEL`, nonzero `QA_RADSAT`, cloud distance outside 1–240 km, `ST_QA` above 5 K, or nonpositive temperature digital values or reflectances. We did not correct artifacts from emissivity changes relative to the ASTER baseline. See [USGS known issues](https://www.usgs.gov/landsat-missions/landsat-collection-2-known-issues). Grasses and shrubs contribute to NDVI. Thermal imagery cannot resolve every tree canopy.

## Site comparisons

For each observation date, we calculated medians for the site and a surrounding band 300–900 m from the nearest interior pixel center. We required at least 80% valid coverage in each zone. Of 196 site-date comparisons, 188 passed. La Sauceda lacks values for 2015, 2016, 2020 and 2023. Each year receives equal weight and must have both dates.

Change equals the mean site-to-surroundings gap after the transition year minus the mean gap before it. The 95% percentile intervals use 10,000 bootstrap draws of whole years with replacement within each period, with seed 12. These descriptive intervals use a small sample. They do not adjust for multiple comparisons, pre-existing trends or autocorrelation. Even an interval that excludes zero cannot establish an effect of the organization’s work.

For a sensitivity check, we selected 300 m cells with complete time series within 8.5 km of the center of Yáñez Cemetery and more than 1.5 km from all seven site centers. We ranked cells by similarity to the cemetery over 2013–2016. For each date we scaled the temperature and NDVI differences by 1.5 °C and 0.04 respectively, summed the squares, averaged across dates and took the square root. We required 900 m between reference cells. We subtracted the mean of 5, 10 or 20 references from the cemetery median. The 2017–2018 data provided a stability check. Reference cells use means and have different geometries. We could not verify their land use or construction histories. This limits causal interpretation.

## Prioritizing field visits

Each 300 m cell uses the mean of valid pixels at 80% minimum coverage. We applied a fixed 2021 mask requiring at least 50% built-up land, class 50, from [ESA WorldCover 2021 v200](https://doi.org/10.5281/zenodo.7254221). We reprojected tiles N27W111 and N27W114 to area fractions. The mask can miss new developments and dispersed communities. © ESA WorldCover project 2021. Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium, CC BY 4.0.

For each scene, we subtracted the median of valid built-up cells. We calculated median temperature anomaly and median NDVI over the eight 2023–2026 scenes, requiring at least seven valid dates. A candidate had to meet all three criteria.

1. Median anomaly in the hottest quarter of urban cells.
2. Positive anomaly on at least three quarters of valid dates.
3. NDVI below the urban median.

The 100-point index uses 60 × heat percentile rank, plus 30 × inverse greenness percentile rank, plus 10 × the fraction of dates above the city reference. Ranks run from 0 to 1. These exploratory weights omit social vulnerability and potential cooling capacity.

The `prioridad` field in [the urban grid](../../results/cuadricula.csv) marks ten thermal candidates at least 1.5 km apart before street screening. For visits, use [the route table](../../results/recorridos.csv) with `revisar=1`. We screened 24 cells by index, with approximately 1.5 km separation. We required two named residential roads within 150 m of the cell center and rejected query windows of about 800 m with industrial or military tags. This conservative filter can miss unnamed roads and areas of mixed land use. The two roads serve as landmarks and may not intersect. Street data © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright).

## Spatial validation

We trained a `RandomForestRegressor` with 100 trees, at least 12 observations per leaf and seed 12. Predictors were median NDVI and built-up fraction. The target was median temperature anomaly in 2023–2026. Five-fold `GroupKFold` validation grouped cells in 3 km blocks. We compared predictions with the training median. Adjacent blocks may retain some spatial dependence, and we have no prospective validation. The model plays no role in ranking routes.

## What an impact study would require

Obtain planting maps by street segment, planting and replacement dates, survival surveys, canopy polygons, irrigation, paving and records of other interventions. Match segments using conditions before the work. For staggered planting, compare each cohort with segments still awaiting treatment. Check for anticipation, parallel trends and effects at placebo dates. If planting and irrigation coincide, estimate their joint effect. Measure air temperature and radiant exposure at pedestrian height in both dry and wet seasons. Evidence from one property cannot establish a citywide effect.
