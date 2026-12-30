"""Rebuild the English biodiversity dashboard. Keep the underlying source tables intact."""
from base64 import b64encode
from pathlib import Path
import re

DOCS = Path(__file__).resolve().parents[1] / "docs"
SOURCE = DOCS / "naturalista.html"
OUTPUT = DOCS / "en" / "naturalista.html"
COPY = {
    "Saltar al contenido": "Skip to content",
    "Hermosillo": "Hermosillo",
    "Calor urbano": "Urban heat",
    "Biodiversidad": "Biodiversity",
    "Metodología": "Methods",
    "Ver video": "Watch video",
    "Biodiversidad en Hermosillo": "Biodiversity in Hermosillo",
    "Cerro Johnson y Panteón Yáñez · Observaciones de Naturalista y datos Landsat de 2013 a 2026": "Cerro Johnson and Panteón Yáñez · iNaturalist observations and Landsat imagery, 2013–2026",
    "Descargar datos": "Download data",
    "Inventario completo · CSV": "Full inventory · CSV",
    "Especies en zonas frescas · CSV": "Species in cooler cells · CSV",
    "Cuatro recorridos · CSV": "Four field sites · CSV",
    "Serie anual · CSV": "Annual data · CSV",
    "Registros en los sitios": "Records across both sites",
    "Registros elegibles": "Eligible records",
    "Especies distintas": "Distinct species",
    "Recorridos sugeridos": "Proposed field visits",
    "Mapa de los sitios": "Site maps",
    "Temperatura relativa al propio sitio · Celdas de 120 m": "Temperature relative to each site’s median · 120 m cells",
    "Calor reciente": "Recent heat",
    "Verdor reciente": "Recent greenness",
    "Cuartil fresco histórico": "Coolest quarter over time",
    "Los mapas tienen escalas distintas y el norte arriba. J1, J2, J3 e Y1 son puntos de verificación propuestos. Elige uno para consultar su ficha.": "North is up on both maps, but the scales differ. Select J1, J2, J3 or Y1 to explore a proposed field visit.",
    "Alcance de la comparación.": "What the maps can tell us.",
    "Ninguno de los 67 registros de las celdas frescas corresponde a mayo o junio. La coincidencia espacial no demuestra que sean refugios térmicos.": "None of the 67 records in the cooler cells came from May or June. We need observations during those months to assess whether these areas offer shelter from the heat.",
    "Ver análisis": "See the analysis",
    "Inventario": "Inventory",
    "Registros": "Observations",
    "Riqueza": "Species richness",
    "Sectores frescos": "Cooler areas",
    "Polinizadores": "Pollinators",
    "Buffel": "Buffelgrass",
    "Recorridos": "Field visits",
    "Consulta / 363 especies": "Explore / 363 species",
    "Inventario de ambos sitios": "Species inventory for both sites",
    "Todos los sitios": "Both sites combined",
    "Cerro Johnson": "Cerro Johnson",
    "Proyecto 19389": "Project 19389",
    "Panteón Yáñez": "Panteón Yáñez",
    "En ambos sitios": "Shared by both sites",
    "Polinizadores potenciales": "Potential pollinators",
    "Limpiar": "Clear",
    "Exportar selección": "Export selection",
    "Especie ↗": "Species ↗",
    "Johnson": "Johnson",
    "De ellas en 19389": "Of those, in 19389",
    "Yáñez": "Yáñez",
    "Las cifras indican observaciones elegibles acumuladas, no individuos. Los enlaces abren las fichas taxonómicas en Naturalista.": "Counts represent eligible observations over the study period. The same individual may appear more than once. Select a species to view its iNaturalist page.",
    "Observaciones por sitio": "Observations by site",
    "Qué podemos atribuir a Caminantes del Desierto": "How do the records relate to Caminantes del Desierto?",
    "El proyecto de colección": "iNaturalist collection project",
    "reúne automáticamente registros de quienes visitan Cerro Johnson. De los 2,988 registros del polígono, 2,633 coinciden con el proyecto. En Yáñez el vínculo es geográfico. No se verificó quién participó en una jornada del colectivo.": "automatically collects observations made by visitors to Cerro Johnson. Of the 2,988 records inside the study boundary, 2,633 also appear in the project. At Yáñez, the link is geographic. We could not verify which observers took part in activities organized by the group.",
    "Universo": "Study area",
    "Elegibles": "Eligible",
    "Especies": "Species",
    "Jornadas": "Observer-days",
    "El proyecto está contenido en Johnson. No se suma dos veces. Hay 39 especies en común entre los sitios. Solo se cuentan organismos sin marca de cultivo o cautiverio, con grado de investigación e identificación de especie o inferior. Por eso el inventario no equivale al contador general de Naturalista ni a un censo de los árboles plantados.": "The project is a subset of Johnson. We count its records only once. The sites share 39 species. We included only research-grade observations identified to species level or finer and excluded organisms flagged as captive or cultivated. This explains why the inventory differs from the iNaturalist total and why it cannot serve as a census of planted trees.",
    "01 / Riqueza de especies": "01 / Species richness",
    "¿Hay más biodiversidad?": "Has biodiversity increased?",
    "Los datos no demuestran un aumento sostenido.": "The records show no clear evidence of a sustained increase.",
    "Comparamos dos trienios completos. Para que un año con muchas visitas no domine, igualamos el número de jornadas por mes del calendario. Una jornada es una persona que aportó al menos un registro elegible en un día.": "We compared two complete three-year periods, matching the number of observer-days for each calendar month to reduce the influence of heavily sampled years. One observer-day represents one person submitting at least one eligible observation at a site on a given date.",
    "Riqueza esperada": "Expected species richness",
    "Jornadas por periodo": "Observer-days per period",
    "Rango del cambio*": "Range of change*",
    "* El rango central del 95 % de 5,000 submuestras equilibradas muestra cuánto varía la diferencia al elegir otras jornadas registradas. No es un intervalo de confianza del cambio ecológico. Los decimales expresan especies esperadas en la submuestra.": "* The middle 95% of 5,000 balanced subsamples shows how much the difference varies when we select different observer-days. This range does not measure uncertainty in ecological change. Fractional values represent the expected number of species in a subsample.",
    "El descenso aparente se reduce al tener en cuenta que las jornadas pasaron de 196 a 88. El resultado depende del periodo. Al comparar 2013–18 con 2020–26 e igualar 91 jornadas por lado, la riqueza esperada del polígono sube de 124 a 133.4. Dentro del proyecto, con 85 jornadas por lado, pasa de 122 a 120.3.": "The apparent decline shrinks once we account for a drop from 196 to 88 observer-days. The choice of years also matters. Comparing 2013–18 with 2020–26 at 91 observer-days per period, expected richness across the site rises from 124 to 133.4 species. Within the collection project alone, at 85 observer-days per period, it falls from 122 to 120.3.",
    "En bruto se registraron 9 especies en el primer trienio y 50 en el segundo. Solo se pueden emparejar seis jornadas por periodo. Al igualar también la intensidad mediante pares especie–jornada, la estimación cambia de 7.4 a 7.9. No hay registros previos a 2019 en la muestra para evaluar el inicio del bosque.": "Observers recorded 9 species in the first three years and 50 in the next three. We could match only six observer-days per period. After also adjusting for effort using species–observer-day pairs, the estimates are 7.4 and 7.9 species. The sample has no records before 2019, so we cannot assess conditions when the urban forest began.",
    "Serie anual observada": "Annual observations",
    "Jornadas de observación": "Observer-days",
    "Jornadas con polinizadores potenciales": "Observer-days with potential pollinators",
    "Registros de buffel": "Buffelgrass records",
    "Jornadas con buffel": "Observer-days with buffelgrass",
    "■ Cerro Johnson": "■ Cerro Johnson",
    "&nbsp;": "&nbsp;",
    "■ Yáñez": "■ Yáñez",
    "&nbsp; · &nbsp; — sin muestra elegible. Corte el 27 de diciembre de 2026.": "&nbsp; · &nbsp; A dash (—) means no eligible observations. Data through December 27, 2026.",
    "02 / Coincidencia espacial": "02 / Spatial overlap",
    "¿Qué especies se registraron en los sectores más frescos?": "Which species did observers find in the coolest areas?",
    "En cada sitio tomamos el cuarto de celdas con menor temperatura superficial relativa en 28 imágenes de mayo y junio. Cruzamos esas zonas con ubicaciones de precisión declarada de hasta 30 metros, sin importar el mes de observación.": "We used 28 Landsat scenes from May and June to identify the coolest quarter of grid cells at each site by relative surface temperature. We then matched observations from any month to those cells, keeping locations with a reported accuracy of 30 m or better.",
    "Especies en Johnson": "Species at Johnson",
    "59 registros en 12 de las 23 celdas frescas. Ocho especies aparecen en dos o más fechas, entre ellas": "Observers submitted 59 records across 12 of the 23 cooler cells. Eight species appeared on at least two dates, including",
    "Cylindropuntia thurberi": "Cylindropuntia thurberi",
    "Bursera laxiflora": "Bursera laxiflora",
    "y": "and",
    "Stenocereus thurberi": "Stenocereus thurberi",
    "Especies en Yáñez": "Species at Yáñez",
    "Ocho registros en dos de las cinco celdas frescas. Solo": "Observers submitted eight records across two of the five cooler cells. Only",
    "Parkinsonia praecox": "Parkinsonia praecox",
    "se repite en dos fechas. La cuadrícula cubre parte de los andadores y de las áreas contiguas.": "appeared on two dates. The grid includes parts of the walkways and adjacent areas.",
    "Los 59 registros de Johnson también pertenecen a la colección 19389. Al exigir una precisión de hasta 15 m quedan 30 especies en celdas frescas de Johnson y 6 en Yáñez.": "All 59 Johnson records also belong to collection project 19389. Requiring location accuracy of 15 m or better leaves 30 species in the cooler cells at Johnson and 6 at Yáñez.",
    "Ver el cuartil fresco en los mapas ↓": "View the coolest quarter on the maps ↑",
    "Ninguno de los 67 registros de esas celdas ocurrió en mayo o junio.": "None of the 67 records in these cells came from May or June.",
    "La coincidencia geográfica no demuestra que estas especies prefieran temperaturas bajas, que buscaran refugio en verano o que causen enfriamiento.": "Spatial overlap alone cannot tell us whether these species prefer lower temperatures, sought shelter from summer heat or contributed to cooling.",
    "Consultar las especies de las zonas frescas por sitio": "Explore species in cooler cells by site",
    "Especie": "Species",
    "Sitio": "Site",
    "Fechas": "Dates",
    "Celdas": "Cells",
    "03 / Fauna": "03 / Wildlife",
    "¿Regresaron los polinizadores?": "Have pollinators returned?",
    "Hay detecciones recientes en ambos sitios, sin evidencia suficiente de un retorno. Johnson tuvo mariposas registradas en 2025 y 2026 después de dos años sin detecciones elegibles. En Yáñez se documentaron mariposas desde 2022 y el colibrí": "Observers recently found potential pollinators at both sites. The evidence is insufficient to establish a return. After two years without eligible butterfly records, Johnson had sightings in 2025 and 2026. At Yáñez, observers documented butterflies from 2022 onward and the broad-billed hummingbird",
    "Cynanthus latirostris": "Cynanthus latirostris",
    "en 2025 y 2026.": "in 2025 and 2026.",
    "Grupo potencial": "Potential pollinator group",
    "Proyecto 19389¹": "Project 19389¹",
    "Registros y especies, en ese orden. ¹ Subconjunto de Johnson. Un cero indica que no hubo observaciones elegibles de ese grupo. En Yáñez, por ejemplo, tres registros de abejas esperan identificación.": "Each entry shows records / species. ¹ Subset of Johnson. A zero means there were no eligible observations of that group. At Yáñez, for example, three bee records still await identification.",
    "En Johnson, la fracción de jornadas con alguno de estos grupos bajó de 29/196 a 3/88 entre los dos trienios. En Yáñez pasó de 1/6 a 7/44. Cambió quién observaba y qué buscaba. Para probar recuperación se necesitan recorridos repetidos con la misma duración y observación directa de visitas a flores.": "At Johnson, the share of observer-days with at least one of these groups fell from 29/196 to 3/88 between the two three-year periods. At Yáñez it changed from 1/6 to 7/44. The observers and their interests also changed. Testing for recovery would require repeated surveys of equal duration and direct observation of flower visits.",
    "04 / Especie invasora": "04 / Invasive species",
    "¿Se expandió el zacate buffel?": "Has buffelgrass spread?",
    "71 de 96": "71 of 96",
    "Dos fechas concentran el 74 % de los registros de Johnson": "Two dates account for 74% of the records at Johnson",
    "71 en dos fechas de julio de 2024 · 6 en el resto de 2024 · 19 en otros años.": "71 on two dates in July 2024 · 6 during the rest of 2024 · 19 in other years.",
    "La diferencia entre publicaciones y días de observación cambia la lectura. Los 77 registros de 2024 corresponden a cuatro fechas y cinco jornadas persona–día. En todo el periodo hay 96 registros de": "The number of submissions can mask how rarely observers visited. In 2024, 77 records came from just four dates and five observer-days. Across the entire study period, observers submitted 96 records of",
    "Cenchrus ciliaris": "Cenchrus ciliaris",
    "en Johnson, de los que 75 pertenecen a la colección. En Yáñez no hay detecciones elegibles.": "at Johnson, including 75 in the collection project. Yáñez had no eligible detections.",
    "Fechas con buffel": "Dates with buffelgrass",
    "Celdas con buffel / observadas": "Cells with buffelgrass / sampled cells",
    "Solo se asignan celdas con precisión de hasta 30 m. En 2024 se pudieron asignar 20 de 77 registros. Las celdas observadas tienen al menos un registro elegible de cualquier especie. No representan parcelas inspeccionadas de forma sistemática.": "We assigned observations to cells only when location accuracy was 30 m or better. In 2024, 20 of 77 records met this criterion. A sampled cell has at least one eligible observation of any species. These cells did not undergo systematic surveys.",
    "No se puede medir expansión ni erradicación.": "These data cannot establish whether buffelgrass spread or was eradicated.",
    "Hay un reporte pendiente de identificar en Johnson de octubre de 2026. Para evaluar el control de buffel conviene volver a parcelas fijas, incluyendo las intervenidas, y medir porcentaje de cobertura tras las lluvias.": "One report from Johnson in October 2026 still awaits identification. To assess control efforts, revisit fixed plots, including treated ones, and measure the percentage of ground covered by buffelgrass after the rains.",
    "05 / Prioridad para verificación": "05 / Field priorities",
    "¿Por dónde empezar a recorrer?": "Where should field visits begin?",
    "En Johnson empezaría por": "At Johnson, start with",
    "J1": "J1",
    ", el punto con mayor exceso térmico de la selección. En Yáñez, por": ", the selected point with the largest temperature difference above its site median. At Yáñez, start with",
    "Y1": "Y1",
    ", en el norte del panteón. Los cuatro centros propuestos estuvieron por encima de la mediana de su propio sitio en las ocho tomas recientes.": ", in the northern part of the cemetery. All four proposed cell centers were warmer than their respective site medians in all eight recent scenes.",
    "Visita": "Visit",
    "Exceso local": "Above site median",
    "NDVI": "NDVI",
    "Días con datos a 180 m": "Days with records within 180 m",
    "Mapa": "Map",
    "El exceso es la mediana de las anomalías de superficie de mayo y junio de 2023 a 2026. Los días con datos indican cobertura de Naturalista de 2023 al corte, con ubicaciones de hasta 30 m y registros silvestres de investigación o pendientes de identificación. No se usaron como indicador de degradación.": "Temperature differences are the median surface temperature anomalies for May and June from 2023 to 2026. Days with records measure iNaturalist coverage from 2023 through the data cutoff. We included research-grade wild observations and those awaiting identification with location accuracy of 30 m or better. We did not use these counts to assess habitat degradation.",
    "La selección combina calor en el cuartil superior del sitio, al menos seis tomas cálidas y NDVI inferior a la mediana local. Quedan 15 celdas candidatas en Johnson y cuatro en Yáñez. Se eligieron hasta tres por sitio, por mayor anomalía, separadas al menos 240 m y con los 16 centros de píxel dentro del límite.": "We screened for cells in the warmest quarter of their site, with at least six warm scenes and a vegetation index (NDVI) below the site median. This left 15 candidates at Johnson and four at Yáñez. We selected up to three cells per site in order of decreasing temperature anomaly, at least 240 m apart and with all 16 pixel centers inside the boundary.",
    "Qué revisar en campo": "What to check in the field",
    "En Johnson, distinguir roca y vegetación desértica sana de suelo alterado antes de proponer acciones. Buscar buffel y regeneración nativa sin intervenir el área protegida. En Yáñez, medir sombra en rutas de paso, estado de árboles, riego y espacio disponible. J3 e Y1 tienen poca cobertura de observaciones cercanas. La falta de reportes no es evidencia de suelo vacío.": "At Johnson, distinguish rock and healthy desert vegetation from disturbed soil before proposing any intervention. Look for buffelgrass and native regeneration without disturbing the protected area. At Yáñez, assess shade along walkways, tree health, irrigation and available space. Few nearby observations exist for J3 and Y1. A lack of reports does not imply bare ground.",
    "Metodología y fuentes": "Methods and sources",
    "Horacio Araiza · Investigación independiente · Fase 2": "Horacio Araiza · Independent research · Phase 2",
    "Datos del 1 de enero de 2013 al 27 de diciembre de 2026. La fase térmica original usó una referencia de reunión en Johnson. Aquí se usa el polígono de la colección en ambos análisis de biodiversidad y temperatura. Los resultados de ambas escalas no son intercambiables.": "The study covers January 1, 2013 through December 27, 2026. The original heat analysis used a meeting point at Johnson as a reference. Here we use the collection project boundary for both biodiversity and temperature. The two spatial scales yield results that are not directly comparable.",
    "Agradecemos a la comunidad de Naturalista que aportó observaciones e identificaciones. Los registros cambian con nuevas identificaciones. No se reproducen fotos, nombres de usuarios ni coordenadas de observaciones.": "Thank you to the iNaturalist community for contributing observations and identifications. Records may change as people refine identifications. This study shares no photos, usernames or individual observation coordinates.",
    "Cerro Johnson en Naturalista": "Cerro Johnson on iNaturalist",
    "Yáñez © OpenStreetMap contributors, ODbL": "Yáñez © OpenStreetMap contributors, ODbL",
    "BioDesierto": "BioDesierto",
    "USGS Landsat": "USGS Landsat",
    "Métodos": "Methods",
    "Tablas y GeoJSON": "Tables and GeoJSON",
    "Horacio Araiza · Investigación independiente": "Horacio Araiza · Independent research",
    "Materiales de difusión": "Outreach materials",
    "Volver arriba ↑": "Back to top ↑",
    "Abrir MP4 ↗": "Open MP4 ↗",
    "Materiales de difusión →": "Outreach materials →",
    "Activa JavaScript para consultar los mapas y las tablas interactivas.": "Enable JavaScript to explore the interactive maps and tables."
}

NAV_CSS = """
/* Third navigation item switches languages at every viewport width. */
@media(min-width:741px) and (max-width:1050px){
  header .bar,header nav,.actions{gap:12px}
  .actions a{font-size:0;gap:0;min-height:36px;min-width:34px;justify-content:center}
  .actions button{padding:7px 9px}
}
@media(max-width:740px){
  header nav{gap:clamp(8px,3vw,20px)}
  header nav a{font-size:clamp(12px,3.5vw,14px)}
}
@media(max-width:390px){
  .actions button svg{display:none}
  .actions{gap:3px}
}
@media(max-width:350px){
  .bar .brand svg{width:26px}
  .bar .brand{font-size:17px}
}
@media(max-width:940px){#recorridos>.line{flex-wrap:wrap}}
@media(max-width:1150px){.switch button{line-height:1.3}}
@media(min-width:741px) and (max-width:940px){#recorridos .switch{flex-wrap:wrap}}
.tabs select{max-width:100%}
"""
LANG_EN = '<a href="en/naturalista.html" lang="en" hreflang="en" title="View in English">English</a>'
LANG_ES = '<a href="../naturalista.html" lang="es" hreflang="es" title="Ver en español">Español</a>'

ATTRS = {
    'Hermosillo, inicio': 'Hermosillo home',
    'Tableros': 'Dashboards',
    'Metodología': 'Methods',
    'Capa de ambos mapas': 'Layer for both maps',
    'Contenido del estudio': 'Study contents',
    'Buscar nombre científico': 'Search by scientific name',
    'Filtrar por nombre científico': 'Filter by scientific name',
    'Filtrar inventario': 'Filter inventory',
    'Serie anual sin estandarizar para ambos sitios': 'Annual observations at both sites before adjusting for effort',
    'Resumen del estudio': 'Study summary',
    'Cerrar video': 'Close video',
    'difusion/index.html#biodiversidad': 'difusion/index.html#biodiversity',
    'fase2.mp4': '../fase2.mp4',
    'fase2.jpg': '../fase2.jpg',
}
HEAD = {
    'es-MX': 'en-US',
    'es_MX': 'en_US',
    'Biodiversidad en Hermosillo': 'Biodiversity in Hermosillo',
    '¿Quién más vive en Hermosillo?': 'Who else lives in Hermosillo?',
    '363 especies registradas en un cerro y un panteón de la ciudad. Conócelas y mira qué se puede concluir de esos registros.':
        'Explore 363 species recorded at a hill and a cemetery in Hermosillo, Mexico. Compare biodiversity and land surface temperatures and see how observation effort shapes the findings.',
    '/hermosillo-calor-urbano/naturalista.html': '/hermosillo-calor-urbano/en/naturalista.html',
    'Un tecolote, una liebre, una cachora con gorra, un correcaminos, una paloma, un colibrí y una mariposa bajo el título «Who else lives in Hermosillo?».':
        'An owl, jackrabbit, lizard in a cap, roadrunner, dove, hummingbird and butterfly below the Spanish title “Who else lives in Hermosillo?”',
}

# English CSV labels at the export boundary preserve field names in the source data.
CSV_LABELS = """const csvFields = {
  anio:'year', registros:'records', registros_elegibles:'eligible_records', jornadas:'observer_days',
  personas:'observers', meses_del_anio:'months_sampled', incidencias:'species_observer_day_pairs',
  riqueza:'species_richness', potenciales_registros:'potential_pollinator_records',
  potenciales_jornadas:'potential_pollinator_observer_days', potenciales_especies:'potential_pollinator_species',
  potenciales_pct_jornadas:'potential_pollinator_pct_observer_days', buffel_registros:'buffelgrass_records',
  buffel_jornadas:'buffelgrass_observer_days', buffel_especies:'buffelgrass_species',
  buffel_pct_jornadas:'buffelgrass_pct_observer_days', nombre:'scientific_name', grupo:'group',
  polinizador_potencial:'potential_pollinator', proyecto_19389:'project_19389',
  exceso_C:'temperature_above_site_median_C', tomas_calidas:'warm_scenes', tomas_validas:'valid_scenes',
  dias_inat_180m:'inaturalist_days_within_180m'
}
"""
JS = {
    "'es-MX'": "'en-US'",
    'function downloadCSV': CSV_LABELS + 'function downloadCSV',
    'const lines = [fields,': 'const lines = [fields.map(f => csvFields[f] || f),',
    "cells:'cuadricula', candidates:'prioritarias', places:'recorridos_urbanos',": "inventario:'species_inventory',",
    "annual:'anual', sites:'comparacion', recorridos:'recorridos_biodiversidad',": "recorridos:'biodiversity_field_visits',",
    "anual:'anual_biodiversidad', termica_lista:'especies_zonas_frescas'": "anual:'annual_biodiversity', termica_lista:'cool_cell_species'",
    "key === 'candidates' ? data.cells.filter(r => +r.candidata) : data[key]": 'data[key]',
    '↳ Proyecto 19389': '↳ Project 19389',
    "signed(range.p025)+' a '": "signed(range.p025)+' to '",
    "'Mariposas'": "'Butterflies'",
    "'Abejas'": "'Bees'",
    "'Colibríes'": "'Hummingbirds'",
    "'Sírfidos'": "'Hoverflies'",
    'Ubicar ↗': 'View ↗',
    '−2 a −1': '−2 to −1',
    '−1 a 0': '−1 to 0',
    '0 a 1': '0 to 1',
    '1 a 2': '1 to 2',
    '25 % más fresco de cada sitio': 'Coolest 25% of each site',
    'Demás celdas': 'Other cells',
    '°C sobre la mediana local': '°C above the site median',
    'tomas cálidas': 'warm scenes',
    'Temperatura relativa al propio sitio': 'Temperature relative to each site’s median',
    'Índice de vegetación (NDVI)': 'Vegetation index (NDVI)',
    'Celdas de 120 m': '120 m cells',
    'Cuadrícula de ': 'Grid for ',
    '°C recientes': '°C (recent)',
    '°C históricos': '°C (historical)',
    ' celdas</figcaption>': ' cells</figcaption>',
    'Cuartil fresco hasta ': 'Coolest quarter at or below ',
    '°C respecto al sitio, 2013–26.': '°C relative to the site median, 2013–26.',
    'Mayo y junio de 2023–26 · 120 m por celda.': 'May and June 2023–26 · 120 m cells.',
    "result.length+(result.length===1?' especie':' especies')": "result.length+' species'",
    'Sin coincidencias con este filtro.': 'No species match this filter.',
    "downloadCSV('especies',result)": "downloadCSV('selected_species',result)",
}

def substitute(text, changes):
    for original, translation in changes.items():
        if original not in text:
            raise ValueError(f'Source string has changed: {original!r}')
        text = text.replace(original, translation)
    return text


def translate_text(match):
    text = match.group(1)
    key = text.strip()
    if re.search(r'[A-Za-záéíóú]', key):
        return text.replace(key, COPY[key])
    return text


def variants():
    source = SOURCE.read_text(encoding='utf-8')
    # Strip only this tool's additions before rebuilding the two nav bars.
    base = source.replace(NAV_CSS, '').replace('      ' + LANG_EN + '\n', '')
    base = base.replace('</style>', NAV_CSS + '</style>', 1)
    spanish = base.replace('    </nav>', '      ' + LANG_EN + '\n    </nav>', 1)
    head, body = base.split('<body ', 1)
    body, script = body.split('<script>\nconst data=', 1)
    data, js = script.split(';\n', 1)
    head = substitute(head, HEAD)
    body = re.sub(r'(?<=>)([^<>]+)(?=<)', translate_text, body)
    body = substitute(body, {'"'+k+'"': '"'+v+'"' for k, v in ATTRS.items()})
    body = body.replace('    </nav>', '      ' + LANG_ES + '\n    </nav>', 1)
    vtt = b64encode((OUTPUT.parent / 'fase2.vtt').read_bytes()).decode('ascii')
    body = body.replace('<track kind="captions"', '<track kind="captions" label="English" srclang="en" default src="data:text/vtt;base64,' + vtt + '"><track kind="captions"', 1)
    english = head + '<body ' + body + '<script>\nconst data=' + data + ';\n' + substitute(js, JS)
    return spanish, english


if __name__ == '__main__':
    es, en = variants()
    SOURCE.write_text(es, encoding='utf-8', newline='\n')
    OUTPUT.write_text(en, encoding='utf-8', newline='\n')

