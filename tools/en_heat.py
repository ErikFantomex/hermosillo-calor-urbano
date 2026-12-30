"""Build docs/en/index.html from the public Spanish heat dashboard.

Run after updating docs/en/es.vtt. Uses only the Python standard library.
The original dataset, analysis and map logic stay in the Spanish source.
"""
from base64 import b64encode
from pathlib import Path
import json
import re

DOCS = Path(__file__).resolve().parents[1] / "docs"
OUT = DOCS / "en"
SOURCE = DOCS / "index.html"

CSS = """@media(min-width:741px) and (max-width:1050px){header .bar,header nav,.actions{gap:12px}.actions a{font-size:0;gap:0;min-height:36px;min-width:34px;justify-content:center}.actions button{padding:7px 9px}}
@media(max-width:740px){header nav{gap:clamp(8px,3vw,20px)}header nav a{font-size:clamp(12px,3.5vw,14px)}}
@media(max-width:390px){.actions button svg{display:none}.actions{gap:3px}}
"""
EN_SWITCH = '<a href="en/index.html" lang="en" hreflang="en" title="View in English">English</a>'
ES_SWITCH = '<a href="../index.html" lang="es" hreflang="es" title="Ver en español">Español</a>'

# Long strings first. Replacements are restricted to the interface and narrative,
# leaving the JSON dataset and JavaScript variable names intact.
UI = {
    'lang="es-MX"': 'lang="en"',
    'content="es_MX"': 'content="en_US"',
    'Calor urbano en Hermosillo': 'Urban heat in Hermosillo',
    'Mapa de la superficie de la ciudad con 28 imágenes de satélite, de 2013 a 2026. Mira dónde coinciden calor persistente y poco verdor.': 'Explore where persistent surface heat and sparse vegetation overlap in Hermosillo, Mexico. The map draws on 28 Landsat scenes from 2013 through 2026.',
    'El calor de Hermosillo, visto desde el espacio': 'Urban heat in Hermosillo, seen from space',
    'Mapa de cuadros de Hermosillo, de verde azulado a rojo según el calor de la superficie, junto a una cachora con gorra.': 'Hermosillo surface temperature grid shaded from teal to red, next to a cartoon lizard in a cap.',
    'hermosillo-calor-urbano/">': 'hermosillo-calor-urbano/en/">',
    'Saltar al contenido': 'Skip to content',
    'Hermosillo, inicio': 'Hermosillo home',
    'Tableros': 'Dashboards',
    'Calor urbano': 'Urban heat',
    'Biodiversidad': 'Biodiversity',
    'Metodología': 'Methods',
    'Ver video': 'Watch video',
    'Temperatura superficial y vegetación en siete áreas de estudio · Mayo y junio de 2013 a 2026': 'Land surface temperature and vegetation at seven sites · May and June, 2013–2026',
    'Descargar datos': 'Download data',
    'Cuadrícula urbana': 'Urban grid',
    'Ocho recorridos': 'Eight walking routes',
    'Plantilla de campo': 'Field survey template',
    'Comparación de sitios': 'Site comparison',
    'Celdas urbanas': 'Urban cells',
    'Celdas prioritarias': 'Priority cells',
    'Recorridos sugeridos': 'Suggested routes',
    'Escenas Landsat': 'Landsat scenes',
    'Mapa urbano': 'City map',
    'Celdas de 300 m': '300 m cells',
    'Capa del mapa': 'Map layer',
    '>Calor<': '>Heat<',
    '>Verdor<': '>Greenness<',
    '>Prioridad<': '>Priority<',
    'Mapa de celdas de Hermosillo. Usa las flechas para desplazarte y + o − para el zoom.': 'Hermosillo grid map. Use arrow keys to pan and + or − to zoom.',
    'Acercar': 'Zoom in',
    'Alejar': 'Zoom out',
    'Restablecer vista': 'Reset view',
    'Solo prioritarias': 'Priority cells only',
    'Ordenar recorridos': 'Sort routes',
    'Por índice': 'By score',
    'Más calor': 'Hottest first',
    'Menor NDVI': 'Lowest NDVI',
    'Buscar calle o ID de celda': 'Search by street or cell ID',
    'Exceso respecto a la mediana urbana. La temperatura superficial no equivale a la del aire.': 'Values show how far surface temperature exceeds the city median. Air temperature can differ.',
    'Ver criterios': 'See criteria',
    'Contenido del estudio': 'Study sections',
    'Serie anual': 'Annual data',
    'Comparar sitios': 'Compare sites',
    'Criterios de prioridad': 'Priority criteria',
    'Evolución por sitio': 'Trends by site',
    'Área de estudio': 'Study site',
    'Indicador anual': 'Annual indicator',
    'Brecha térmica (°C)': 'Temperature gap (°C)',
    'Verdor relativo (NDVI)': 'Relative greenness (NDVI)',
    'Promedio anual del sitio menos su entorno (300–900 m). El color ocre señala 2019, año de transición excluido de los dos promedios. Una raya indica que faltan datos.': 'Annual mean difference between the site and its surroundings (300–900 m). The shaded bar marks 2019, a transition year excluded from both period averages. A dash indicates missing data.',
    'Consultar valores anuales': 'View annual values',
    '>Año<': '>Year<',
    'Brecha (°C)': 'Gap (°C)',
    'NDVI relativo': 'Relative NDVI',
    'BOSQUE MEMORIAL YÁÑEZ': 'YÁÑEZ MEMORIAL FOREST',
    'Más vegetación, la misma brecha térmica': 'More vegetation, the same temperature gap',
    '>Periodo<': '>Period<',
    '>Predio<': '>Site<',
    '>Anillo<': '>Surrounding ring<',
    'NDVI predio': 'Site NDVI',
    'NDVI anillo': 'Ring NDVI',
    '¿Cuánto depende del método?': 'How sensitive is the result to the method?',
    'COMPARACIÓN ENTRE SITIOS': 'SITE COMPARISON',
    '¿Dónde se redujo la diferencia?': 'Where did the gap narrow?',
    '>Área<': '>Site<',
    'Cambio °C': 'Change (°C)',
    'Rango 95 %': '95% interval',
    '>Años<': '>Years<',
    'Brecha con el anillo de 300 a 900 m. Valores negativos del cambio indican reducción relativa. El rango es exploratorio. Los años incluyen 2019 cuando está disponible.': 'Temperature gap relative to the 300–900 m ring. Negative changes indicate a relative decrease. Intervals are exploratory. Year counts include 2019 where available.',
    'Qué documentan los registros': 'What the records show',
    'PRIORIDAD TERRITORIAL': 'FIELD PRIORITIES',
    'Ocho recorridos para buscar sombra': 'Eight routes to check for shade',
    'Antes de decidir dónde plantar': 'Before choosing where to plant',
    'Qué aportó el aprendizaje automático': 'What machine learning added',
    'MÉTODO &nbsp; / &nbsp; ALCANCE': 'METHODS &nbsp; / &nbsp; SCOPE',
    'Cómo verificar los resultados': 'How to verify the findings',
    'Código, datos y metodología en GitHub': 'Code, data and methods on GitHub',
    'Informe independiente · Corte documental 27 de diciembre de 2026': 'Independent study · Records through December 27, 2026',
    ' vía Microsoft': ' via Microsoft',
    'Investigación independiente': 'Independent research',
    'Materiales de difusión': 'Videos and resources',
    'Volver arriba': 'Back to top',
    'Resumen del estudio': 'Study summary',
    'Cerrar video': 'Close video',
    'Abrir MP4': 'Open MP4',
    'Activa JavaScript para consultar los mapas y las tablas interactivas.': 'Enable JavaScript to explore the interactive maps and tables.',
    'difusion/index.html#calor': 'difusion/index.html#heat',
    '"portada.jpg"': '"../portada.jpg"',
    '"hermosillo.mp4"': '"../hermosillo.mp4"',
}

# Anchor each paragraph to a unique source prefix, so adding or moving
# paragraphs cannot silently assign a finding to the wrong site.
REPORT = {
    'En 2013–2018 la superficie': 'In 2013–2018, the surface of Panteón Yáñez cemetery was <b>2.35 °C</b> warmer than its surroundings. In 2020–2026, the gap was again <b>2.35 °C</b>. The mean gap changed by less than 0.01 °C. Resampling years gave an exploratory interval of −0.52 to +0.47 °C for that change.',
    'La temperatura superficial aumentó': 'Mean surface temperature rose by about 1.59 °C at both the site and its surroundings between samples. Weather and satellite overpass dates vary, so the two means cannot establish a local climate trend. The site’s greenness advantage grew by 0.031 units on the Normalized Difference Vegetation Index (NDVI).',
    'En mayo la brecha': 'The gap narrowed by 0.245 °C in May and widened by 0.245 °C in June. Excluding 2020, an unusually cool year in relative terms, gave a combined change of +0.21 °C.',
    'Frente a un anillo': 'Using a more distant ring (900–1,500 m), the gap widened by 0.10 °C. Using 5, 10 and 20 comparison cells with similar baseline patterns, it narrowed by 0.22, 0.24 and 0.25 °C, respectively.',
    'La brecha ya crecía': 'The gap was already widening by about 0.14 °C per year in 2013–2018. With ten comparison cells, the average gap shifted from −0.10 °C in the fitting period (2013–2016) to +0.03 °C in the validation period (2017–2018). The comparison sites do not guarantee parallel trends.',
    'Al dividir geométricamente': 'Splitting the site geometrically gave a change of +0.10 °C in the northern half and +0.01 °C in the southern half. The medians of the two halves are not additive. Both halves include areas outside the plantings.',
    '<mark>No hay una estimación': '<mark>The data cannot reliably estimate how much cooling the planting caused across the entire site.</mark> The next step is to measure Garmendia and Walkway 10 separately. A <a href="https://www.instagram.com/cddesierto/reel/DVjQHvcgmYV/">report of 130 palo verde trees</a> documents work at Garmendia. Survival rates and shade cover remain unknown.',
    'El entorno del Camellón': 'The area around Camellón Botánico showed the largest observed decrease, <b>−0.26 °C</b>. Its interval includes zero. The reported restoration area covers 2,500 m², about 3.5% of the study circle. The satellite picks up vegetation, pavement and buildings together. These results cannot establish which intervention was most effective.',
    'El corte de 2019': 'Using 2019 as the dividing year lets us compare the same periods. Only at Yáñez did that date coincide with the general start of planting. Insufficient coverage ruled out four years at La Sauceda, two in each period. That left just four years before and five after the cutoff.',
    'En <a href="https://caminantesdeldesierto.org/cerro-johnson': 'At <a href="https://caminantesdeldesierto.org/cerro-johnson">Cerro Johnson</a>, the first reported intervention took place in November 2017. Moving the cutoff to that date shifted the temperature gap at the meeting point from −0.32 to +0.25 °C. Invasive species control, fires and terrain prevent us from attributing this change to tree planting.',
    'De 463 convocatorias': 'Of 463 event notices through the cutoff date, 123 mention Yáñez or BMY (Bosque Memorial Yáñez). The available calendar begins in July 2025. We excluded 80 later events. The <a href="https://www.instagram.com/cddesierto/reel/DK-h7u9yUlq/">sixth anniversary in 2025</a> supports the start year. Activities include planting, pruning and watering, as the <a href="https://www.instagram.com/cddesierto/p/DI7wCLLNYPm/">Artemisa report</a> illustrates.',
    'La <a href="https://caminantesdeldesierto.org/bmy': 'The <a href="https://caminantesdeldesierto.org/bmy">forest profile</a> lists 195 and 1,200 trees in different sections. The Sombra360 map recorded 776 trees planted and 207 adopted. We kept the counts separate and did not use them to estimate survival. Bikes &amp; Trees, Parque La Antena and other projects without verifiable site boundaries remain in the documentary archive.',
    'En una ventana': 'Within a 30 × 30 km area, 1,499 urban cells had enough data. Of these, 180 combined persistent heat and low greenness. We reviewed streets in 24 spatially separated candidate cells. Eight met the residential street criterion. <b>These are starting points for field visits.</b> The map opens on the central area. Zoom out to see the full grid. The °C value shows observed surface heat above the city median. It does not predict cooling.',
    'Para ser prioritaria': 'A priority cell must be in the hottest 25% of cells, exceed the city median in at least 75% of its valid observations and have below-median greenness. The score combines heat rank (60%), scarcity of vegetation (30%) and persistence of heat (10%).',
    'Un área de alta': 'A hot spot may be an industrial yard, a roof or a highway. For example, H7464 reached +11.80 °C. We excluded it from the walking routes because we found no named residential streets within the search radius. On the full map, gray areas fell outside the urban selection or had insufficient data.',
    'En cada recorrido': 'On each route, count pedestrians, measure shade at midday and in the afternoon and locate bus stops, schools and crossings. Check sidewalk width, utilities, soil, water availability and who would maintain the trees. Prioritize busy routes that lack shade and can support tree survival. Assessing social benefits will also require data on vulnerable populations, exposure and costs.',
    'Con verdor y fracción': 'A random forest used greenness and built-up fraction to estimate the surface temperature anomaly. Its mean absolute error was <b>0.93 °C</b>, compared with <b>1.32 °C</b> for a median baseline. We held out entire geographic blocks for validation. The model describes associations across areas in the same period. Route selection used observed temperatures and explicit criteria. We did not simulate cooling per tree.',
    'Estudio independiente': 'This independent study covers seven areas linked to Caminantes del Desierto. At Panteón Yáñez, greenness increased relative to the surrounding area. The mean surface temperature gap remained +2.35 °C in both periods.',
    'Una imagen diurna': 'We used one daytime Landsat 8 or 9 scene for each May and June from 2013 through 2026. The satellite measures radiometric surface temperature at a native thermal resolution of 100 m, distributed on a 30 m grid. These measurements do not capture air temperature at pedestrian height, nighttime conditions or the citywide urban–rural temperature difference.',
    'Se compararon medianas': 'We compared same-day medians inside and outside each site. The cemetery and La Sauceda use OpenStreetMap polygons. The other sites use circles with a 150 m radius around meeting points from the event calendar. We compared periods by year. The intervals capture only part of the uncertainty from date selection, emissivity, temporal dependence and land-use changes.',
    'Para comprobar la sombra': 'To verify shade along walkways, map the boundaries of each segment by date, measure live canopy cover and record irrigation. Match routes with similar paving, orientation and traffic. Use synchronized, shielded sensors at 1.5 m above ground and measure globe temperature during wet and dry weeks. Compare shaded and exposed locations at the same time of day. Document concurrent construction and retain unplanted segments for follow-up.',
}

JS = {
    "'es-MX'": "'en-US'",
    "'Exceso térmico (°C)'": "'Surface anomaly (°C)'",
    "'Verdor (NDVI)'": "'Greenness (NDVI)'",
    "'Índice de prioridad'": "'Priority score'",
    "' a '": "' to '",
    "'Celda prioritaria'": "'Priority cell'",
    "'Celda urbana'": "'Urban cell'",
    '· &nbsp; Índice ': '· &nbsp; Score ',
    'Sin coincidencias. Busca una calle de los ocho recorridos o escribe un ID completo, como H3229.': 'No matches. Search for a street on one of the eight routes or enter a full cell ID, such as H3229.',
    "'Sin datos'": "'No data'",
    'Valores en la tabla anual.': 'See the annual table for values.',
    "cells:'cuadricula', candidates:'prioritarias', places:'recorridos_urbanos',": "cells:'urban_grid', candidates:'priority_cells', places:'walking_routes',",
    "annual:'anual', sites:'comparacion', recorridos:'recorridos_biodiversidad',": "annual:'annual', sites:'site_comparison', visitas:'field_survey',",
    "anual:'anual_biodiversidad', termica_lista:'especies_zonas_frescas'": "",
}
COLUMNS = {
    'sitio':'site', 'anio':'year', 'brecha':'gap_C', 'ndvi_relativo':'relative_NDVI',
    'antes':'gap_2013_2018_C', 'despues':'gap_2020_2026_C', 'cambio':'change_C',
    'p025':'p025_C', 'p975':'p975_C', 'anillo_lejano':'outer_ring_change_C',
    'solo_mayo':'may_change_C', 'solo_junio':'june_change_C', 'cambio_NDVI':'NDVI_change',
    'previa_C_anual':'previous_trend_C_per_year', 'sin_2020':'change_excluding_2020_C',
    'anios':'years', 'prioridad':'priority_rank', 'fila':'row', 'anomalia':'anomaly_C',
    'persistencia':'persistence', 'construido':'built_up_fraction', 'indice':'score',
    'candidata':'priority_cell', 'revisar':'survey', 'calles':'streets', 'vias':'roads',
    'usos_cercanos':'nearby_land_uses', 'zona':'cell_id','referencias':'landmarks',
    'exceso_C':'anomaly_C', 'fecha':'date', 'hora':'time', 'peatones_15min':'pedestrians_15min',
    'sombra_pct':'shade_pct', 'ancho_m':'width_m', 'agua':'water', 'obstaculos':'obstacles',
    'responsable':'responsible_party', 'notas':'notes',
}


def replace_all(text, translations):
    for source in sorted(translations, key=len, reverse=True):
        if source not in text:
            raise ValueError(f"Translation anchor not found: {source!r}")
        text = text.replace(source, translations[source])
    return text


def generate():
    spanish = SOURCE.read_text(encoding="utf-8")
    if EN_SWITCH not in spanish:
        spanish = spanish.replace("    </nav>", "      " + EN_SWITCH + "\n    </nav>", 1)
    if CSS not in spanish:
        spanish = spanish.replace("</style>", CSS + "</style>", 1)

    html, script = spanish.split('<script>\nconst data=', 1)
    original_data, code = script.split(';\n', 1)
    for prefix, translation in REPORT.items():
        pattern = r'(<(?:p|li)>)' + re.escape(prefix) + r'.*?(?=</(?:p|li)>)'
        html, count = re.subn(pattern, lambda m: m[1] + translation, html)
        if count != 1:
            raise ValueError(f"Expected one paragraph starting with {prefix}, got {count}")
    html = replace_all(html, UI).replace(EN_SWITCH, ES_SWITCH)
    if ES_SWITCH not in html:
        raise ValueError("Missing Spanish switch")
    captions = b64encode((OUT / 'es.vtt').read_bytes()).decode("ascii")
    html, count = re.subn(r'<track kind="captions"[^>]+>',
                          '<track kind="captions" label="English" srclang="en" default '
                          f'src="data:text/vtt;base64,{captions}">', html)
    if count != 1:
        raise ValueError("Unexpected number of caption tracks")
    # Keep scientific and geographical identifiers as in the Spanish release.
    data = original_data.replace('UNISON · vivero', 'UNISON · nursery').replace('UNISON · riego', 'UNISON · irrigation')
    assert len(json.loads(data)['cells']) == 1499
    code = replace_all(code, JS)
    code = code.replace('const lines = [fields,', 'const columns = ' + json.dumps(COLUMNS)
                        + '\n  const lines = [fields.map(f => columns[f] || f),')
    english = html + '<script>\nconst data=' + data + ';\n' + code
    if SOURCE.read_text(encoding="utf-8") != spanish:
        SOURCE.write_text(spanish, encoding="utf-8")
    (OUT / "index.html").write_text(english, encoding="utf-8")


if __name__ == "__main__":
    generate()
