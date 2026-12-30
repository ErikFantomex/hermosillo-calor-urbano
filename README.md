# ¿Se puede enfriar Hermosillo?

[English version](README.en.md)

**Sonora, México · 2013–2026 · Horacio Araiza**

[Explorar el informe y el mapa](https://erikfantomex.github.io/hermosillo-calor-urbano/) · [Ver el video en español](https://erikfantomex.github.io/hermosillo-calor-urbano/hermosillo.mp4) · [Metodología](research/metodo.md) · [Portafolio](https://horaciodot.dev/)

Investigación independiente sobre la temperatura de la superficie y el verdor en siete áreas vinculadas a proyectos de Caminantes del Desierto. Combina 28 escenas Landsat, cartografía de suelo construido y validación espacial de un bosque aleatorio.

## Edición pública · Vete por la sombrita

[Tableros en horaciodot.dev](https://horaciodot.dev/calor-y-biodiversidad-en-hermosillo/) · [Galería con once reels y dos películas](https://erikfantomex.github.io/hermosillo-calor-urbano/difusion/index.html)

La carpeta **docs/** contiene la edición terminada de los tableros y la galería. Las instrucciones de regeneración de HTML y video que aparecen más abajo corresponden a la edición de análisis anterior. Ejecuta esas herramientas en una copia para conservar la edición publicada.

## Fase 2 · Naturalista y Landsat

**[Explorar la biodiversidad de Cerro Johnson y el Panteón Yáñez](https://erikfantomex.github.io/hermosillo-calor-urbano/naturalista.html)** · [Inventario en CSV](results/bio_inventario.csv) · [Cuadrícula para QGIS](results/bio_cuadricula.geojson) · [Guía de reproducción](research/naturalista.md)

Al filtrar las ubicaciones públicas dentro de los dos polígonos quedaron 3,452 registros. Entre ellos, 1,959 cumplen los criterios del inventario, con 363 especies distintas. Los 2,633 registros de la colección 19389 se identifican por separado dentro de Johnson. Se comparan trienios ajustando el número de jornadas por mes, se describen los polinizadores potenciales y el buffel, y se proponen cuatro verificaciones de campo.

En el cuarto más fresco de las celdas de cada sitio se documentaron 34 especies en Johnson y 7 en Yáñez. Ninguna de esas observaciones ocurrió en mayo o junio, los meses de la serie térmica. Los mapas son una comparación espacial. No prueban refugio térmico, recuperación ni causalidad.

## Fase 1 · Tres resultados

| Pregunta | Evidencia |
| --- | --- |
| ¿Se enfrió el Panteón Yáñez? | La diferencia media con su entorno fue **+2.35 °C** tanto en 2013–2018 como en 2020–2026. Su ventaja relativa en NDVI aumentó 0.031. |
| ¿Dónde disminuyó más la brecha? | En el entorno del Camellón Botánico bajó 0.26 °C. El intervalo exploratorio incluye cero y la señal abarca superficies vecinas. |
| ¿Dónde buscar sombra? | De 1,499 celdas urbanizadas, 180 cumplen los criterios de calor y vegetación. De 24 revisadas en el mapa, ocho pasaron el filtro de calles residenciales. |

La temperatura superficial satelital no mide el confort al caminar. Con diez referencias emparejadas, el cambio relativo de Yáñez fue −0.24 °C. La sensibilidad a la referencia y las fechas de intervención incompletas impiden atribuir el cambio a la plantación. El modelo tiene un error absoluto medio de 0.93 °C frente a 1.32 °C de la mediana en cinco particiones espaciales. No pronostica grados de enfriamiento por árbol.

## Consultar el estudio

Abre `docs/index.html` en un navegador. El mapa y las gráficas funcionan sin conexión. Para servir el informe y los subtítulos por HTTP desde la raíz del repositorio con Docker Compose v2, ejecuta

```sh
docker compose up --build web
```

Visita [localhost en el puerto 8080](http://localhost:8080). Para detenerlo usa Ctrl+C y `docker compose down`. El servidor Nginx corre sin privilegios y solo publica el directorio web.

## Estructura

| Ruta | Contenido |
| --- | --- |
| [src/](src/) | Descarga, máscaras, estadística, validación, calles y generación del informe |
| [data/areas.geojson](data/areas.geojson) | Dos polígonos y cinco referencias de reunión con radio de análisis |
| [results/](results/) | CSV, métricas y polígonos para QGIS en WGS84 |
| [research/](research/) | Fuentes documentales, conteos y decisiones metodológicas |
| [templates/](templates/) | Plantilla del visor |
| [docs/](docs/) | Versión publicada en GitHub Pages, video y subtítulos |
| [video/](video/) | Animación de datos con Pillow y FFmpeg |
| [tests/](tests/) | Pruebas de consistencia del corte publicado |

## Reproducir

Desde la raíz, con Python 3.12, crea y activa un entorno virtual. Las pruebas de la instantánea y la regeneración del visor a partir de los resultados incluidos no requieren descargas.

```sh
python tests/check.py
python src/informe.py
python src/bio_informe.py
python tests/check_bio.py
```

Con Docker, la construcción del perfil de análisis ejecuta ambas comprobaciones en Linux.

```sh
docker compose --profile analysis build analysis
docker compose run --rm analysis python tests/check.py
```

Para recalcular desde las fuentes se necesita internet. Trabaja en una copia porque los scripts actualizan las tablas. Los recortes pesados se guardan en `datos/`, excluido de Git. El orden de ejecución es

```sh
python -m pip install -r requirements.txt
python src/serie.py
python src/urbano.py
python src/medir.py
python src/evaluar.py
python src/contraste.py
python src/calles.py
python src/campo.py
python src/informe.py
python tests/check.py
```

En Docker sustituye cada llamada a Python por `docker compose run --rm analysis python` seguida del script. Los volúmenes conservan datos, resultados y visor. Comprueba que haya 28 escenas antes de medir. Si falla una descarga, serie.py retoma los archivos faltantes. El catálogo y las calles pueden cambiar. Las pruebas detectan diferencias con el corte publicado el 27 de diciembre de 2026. Revisa los textos editoriales y el video antes de publicar otro corte.

Para recrear la animación, configura `FONT_DIR` con la carpeta de fuentes Arial, Arial Bold y Georgia incluyendo separador final, instala FFmpeg en PATH y ejecuta `python video/render.py ruta/a/narracion.wav` después de medir. El video publicado incluye la voz sintética mexicana creada con Sound. El archivo privado de voz queda fuera de Git.

## Datos abiertos y límites

- [USGS Landsat Collection 2 L2](https://www.usgs.gov/landsat-missions/landsat-collection-2-surface-temperature) vía [Planetary Computer](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2). Los identificadores se encuentran en [observaciones.csv](results/observaciones.csv).
- [ESA WorldCover 2021 v200](https://doi.org/10.5281/zenodo.7254221), CC BY 4.0, agregado a fracciones construidas. Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.
- [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Las calles orientan visitas, sin validar el espacio para plantar.
- [Caminantes del Desierto](https://caminantesdeldesierto.org/). Las convocatorias y los conteos acumulados tienen alcances distintos. Las referencias de redes son parciales. Este trabajo no implica aval de la organización.
- [Naturalista / iNaturalist](https://www.inaturalist.org/projects/19389). Gracias a las personas que observaron e identificaron organismos. Se comparten agregados sin nombres, fotos ni puntos individuales. La colección es automática y no implica afiliación de los observadores.

Para trabajo de campo usa [visitas.csv](results/visitas.csv). El mapa puede revisarse en QGIS con [cuadricula.geojson](results/cuadricula.geojson). La columna prioridad es térmica. Para recorridos consulta [recorridos.csv](results/recorridos.csv) con revisar igual a 1.

