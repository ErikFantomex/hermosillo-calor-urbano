# ¿Qué especies se documentaron en los sectores más frescos?

La comparación es espacial. Para cada predio se superpusieron las observaciones de todos los meses con el patrón de temperatura de la **superficie** en las 28 escenas de mayo y junio. Ninguna observación que pasó los filtros y cayó en los sectores más frescos se hizo en esos dos meses. Por tanto, los datos no permiten inferir qué especies buscaron refugio durante el calor ni qué especies produjeron enfriamiento.

| Medida | Cerro Johnson | Panteón Yáñez |
| --- | ---: | ---: |
| Celdas utilizables de 120 m | 91 | 17 |
| Celdas en el cuartil más fresco | 23 | 5 |
| Límite superior de anomalía térmica para ese cuartil | −0.98 °C | −0.64 °C |
| Registros de investigación silvestres identificados hasta especie o inferior | 1,665 | 294 |
| De ellos, con precisión declarada positiva de hasta 30 m | 639 | 51 |
| Con celda térmica utilizable | 634 | 46 |
| Registros en celdas más frescas | 59 | 8 |
| Celdas más frescas con algún registro aceptado | 12 | 2 |
| Especies en esas celdas | 34 | 7 |
| Especies documentadas allí en dos o más fechas | 8 | 1 |

En Johnson se documentó *Cylindropuntia thurberi* en cuatro fechas en sectores frescos. *Bursera laxiflora*, *Stenocereus thurberi* y el buffel (*Cenchrus ciliaris*) aparecieron en tres fechas cada uno. En Yáñez la única especie documentada en dos fechas en estos sectores fue *Parkinsonia praecox*. Los conteos incluyen organismos observados en cualquier momento del periodo y no equivalen a individuos únicos, árboles plantados ni ejemplares supervivientes.

## Cálculo y sensibilidad

1. Se aplicaron las [máscaras de la fase 1](metodo.md) a los recortes originales y los [límites de los sitios](../data/sitios_bio.geojson). Estas geometrías reemplazan las aproximaciones puntuales de la fase 1 donde corresponde. En cada escena se restó la mediana térmica de todos los píxeles válidos del sitio a la temperatura media de la parte interior de cada celda. Se exigió al menos un 80 % de datos válidos en el sitio y en la parte interior de la celda.
2. Cada celda agrupa 4 × 4 píxeles de 30 m en UTM 12N. Se exigieron al menos ocho centros dentro del polígono, 24 de 28 observaciones térmicas válidas y siete de las ocho más recientes. El valor final es la mediana de anomalías válidas por celda. Se clasificaron como más frescas las celdas con valor inferior o igual al percentil 25 del sitio, calculado por interpolación lineal. Una celda fresca respecto a su predio puede seguir siendo muy caliente en términos absolutos.
3. Se usaron puntos públicos de iNaturalist dentro del sitio, descartando los ocultos y los ejemplares cautivos o cultivados. Se admitió únicamente grado de investigación y se agregaron subespecies por identificador de especie. Se eliminaron duplicados por identificador de observación. Las coordenadas se asignaron a su celda, sin imputar sitios vecinos ni publicar puntos de especies.
4. Con precisión de hasta 15 m quedan 30 especies en las celdas más frescas de Johnson y seis en Yáñez. Con hasta 60 m quedan 35 y siete. Si el radio de precisión de hasta 30 m debe caber dentro de la celda quedan 30 y cinco. Al sustituir el mapa térmico por el de 2023–2026 y conservar las observaciones de todos los años quedan 32 y siete. La escasa cobertura resalta la necesidad de muestrear sectores cálidos y frescos con el mismo esfuerzo durante mayo y junio.

## Productos

- [Resumen y pruebas de sensibilidad](../results/bio_termica.csv). La fila principal por sitio usa `temp_rel`, 30 y `all`. La opción `interior` comprueba el radio de precisión respecto al borde de la celda. Los días se cuentan por fecha de observación.
- [Todas las especies detectadas en el cuartil más fresco](../results/bio_termica_lista.csv) y [subconjunto con dos o más fechas](../results/bio_termica_especies.csv). Los campos `total_obs` y `total_days` incluyen todas las celdas utilizables del sitio con los mismos filtros. El campo `taxon_id` identifica a la especie en [iNaturalist](https://www.inaturalist.org/).
- [Celdas térmicas](../results/bio_termica_celdas.csv). `row` y `col` son índices desde cero en la malla de 120 m, con origen superior izquierdo en 488865 E, 3231855 N (EPSG:32612). `temp_rel` corresponde a 2013–2026. `temp_recent` y `ndvi_recent` resumen las ocho escenas de 2023–2026. `hot_recent` es la fracción de escenas recientes válidas por encima de la mediana térmica del sitio.
- Para repetir el cruce, ejecutar `python src/bio_termica.py` desde la raíz después de obtener la tabla local de Naturalista y los 28 archivos NPZ de Landsat. No se requieren datos de identificación de observadores para este cálculo.
