# Fase 2 · Registro de datos y reproducción

[Visor de biodiversidad](../docs/naturalista.html) · [Esfuerzo y riqueza](tendencias.md) · [Método térmico](cruce.md) · [Serie Landsat](metodo.md)

## Qué incluye el corte

Agradecemos a las personas que registraron e identificaron organismos en [Naturalista México](https://mexico.inaturalist.org/). Se consultó la [API pública de iNaturalist](https://api.inaturalist.org/v1/docs/) por fecha de observación entre 2013-01-01 y 2026-12-27, inclusive. Las determinaciones y las ubicaciones públicas pueden cambiar. El 2026 no es un año completo. El contraste principal utiliza 2020–2022 y 2023–2025.

Caminantes del Desierto documenta su labor en [Cerro Johnson](https://caminantesdeldesierto.org/cerro-johnson), [BioDesierto](https://caminantesdeldesierto.org/biodesierto) y [Bosque Memorial Yáñez](https://caminantesdeldesierto.org/bmy). El [proyecto 19389](https://www.inaturalist.org/projects/area-natural-protegida-parque-central-cerro-johnson) es una [colección automática](https://help.inaturalist.org/en/support/solutions/articles/151000170794-what-are-projects-) basada en el [lugar 153327](https://api.inaturalist.org/v1/places/153327). Se cruzaron sus identificadores de observación con los del polígono. No se infirió afiliación de ningún observador. Yáñez usa la [vía 30003128 versión 8](https://www.openstreetmap.org/way/30003128), © OpenStreetMap contributors, ODbL. El contorno de Johnson es el de Naturalista, no una delimitación legal verificada del área protegida.

| Filtro de localización | Johnson | Yáñez |
|---|---:|---:|
| Rectángulo con fechas acotadas, todas las calidades | 3,330 | 520 |
| Ubicación protegida o sin punto | 4 | 1 |
| Fuera del perímetro | 338 | 55 |
| Dentro antes de filtrar calidad | 2,988 | 464 |
| De ellos, cultivo o cautiverio | 41 | 72 |
| Grado de investigación en cualquier rango | 1,669 | 294 |
| Silvestres a nivel de especie o inferior con grado de investigación | 1,665 | 294 |

Las últimas tres filas describen subconjuntos. Los 2,633 registros de la colección están incluidos en los 2,988 de Johnson. Las cifras previas de la API y la riqueza filtrada no tienen el mismo denominador. Para calcular las especies se usa el identificador de especie, agrupando subespecies y variedades. De las 332 especies de Johnson, 312 se detectaron también en el subconjunto de la colección. En Yáñez se cuentan 70 especies, 39 compartidas con Johnson. Los registros cultivados siguen en el balance de cobertura pero se excluyen del análisis silvestre. Este inventario no sirve para estimar supervivencia de árboles plantados.

[Auditoría de cobertura](../results/bio_cobertura.csv) · [Resumen por universo](../results/bio_resumen.csv) · [Inventario](../results/bio_inventario.csv) · [Subconjunto de la colección](../results/bio_proyecto.csv)

## Controles y alcance

- La riqueza estandarizada es una esperanza hipergeométrica exacta. Para mostrar sensibilidad se hicieron 5,000 pares de submuestras sin reemplazo equilibradas por mes del año dentro de cada trienio, semilla 20261227. Los percentiles de la diferencia representan variación al seleccionar jornadas disponibles. No contemplan días que nadie visitó, experiencia, búsqueda dirigida, lluvia o diferencias de detectabilidad. El rango incluye cero en los tres universos.
- Los denominadores de los grupos potencialmente polinizadores son jornadas con al menos una identificación elegible de cualquier organismo. No se presupone que se buscaran flores en cada salida. En Yáñez, el colibrí de pico ancho se identificó como *Cynanthus latirostris*. No se infiere polinización de una fotografía de un individuo.
- En [buffel](../results/bio_buffel.csv), días son fechas únicas, mientras que jornadas cuentan personas por fecha. Solo los registros con precisión declarada positiva de hasta 30 m dentro de la cuadrícula térmica válida se usan para el recuento espacial. Los periodos desiguales describen el episodio de 2024. El polígono de Johnson suma 96 registros elegibles, de ellos 75 en la colección. En 2024 hubo 77 del polígono, pero se georreferenciaron solo 20 en la malla. No interpretar celdas con reportes como superficie invadida.
- Los sitios no se comparan por su temperatura absoluta. Las anomalías se calculan respecto a la mediana de cada predio en cada fecha. Los resultados del primer estudio para el punto de reunión del cerro no representan este polígono. El cruce principal detectó las mismas 34 especies en zonas frescas de Johnson usando [solo la colección](../results/bio_termica_proyecto_lista.csv). Las observaciones son de todos los meses y no son mediciones simultáneas a los pasos satelitales.
- Para priorizar caminatas se exigen al menos seis anomalías positivas entre las ocho imágenes recientes, mediana de anomalía positiva en el cuartil superior del sitio y NDVI por debajo de la mediana de las celdas del sitio. De las 15 candidatas en Johnson y cuatro en Yáñez se toman como máximo tres por sitio, con los 16 centros de píxel dentro y separación de al menos 240 m, en orden de exceso térmico. La falta de registros no sube ni baja la prioridad. Se informa el número de días con datos de calidad research o needs_id sin marca de cultivo, de 2023 al corte, precisión positiva hasta 30 m y a 180 m del centro, agrupado por intervalos. El criterio no evalúa viabilidad, derechos de paso ni seguridad. Los centros son referencias de mapa para planificar desde rutas permitidas.
- Propuesta para campo. Visitar J1 y Y1 primero y emparejar cada punto con un sector fresco del mismo lugar y uso comparable. Repetir recorridos con personal, hora y duración similares en mayo–junio y después de las lluvias. Registrar también resultados sin detecciones, flores disponibles, visitas florales, cobertura de buffel, sombra, sustrato, humedad y riego. Validar que el suelo esté alterado antes de proponer restauración en el desierto. Respetar las reglas de acceso de cada sitio.

## Ejecución desde la raíz del repositorio

Para leer el informe publicado solo hace falta un navegador. Para rearmarlo con los agregados incluidos basta Python 3.12. La prueba de interfaz opcional usa Node sin paquetes.

~~~sh
python src/bio_informe.py
python tests/check_bio.py
node tests/visor_bio.cjs
~~~

Para volver a consultar las fuentes, trabajar en una copia, instalar las dependencias de requirements.txt y obtener primero las 28 escenas de la fase térmica con python src/serie.py si no están en la carpeta datos. No hace falta WorldCover para esta fase. Si existen las escenas originales en ../datos también se pueden usar. El proceso de descarga usa pausas entre peticiones y reutiliza páginas locales, sin credenciales.

~~~sh
python src/naturalista.py
python src/bio_tendencias.py
python src/bio_termica.py
python src/bio_control.py
python src/bio_prioridad.py
python src/bio_informe.py
python tests/check_bio.py
~~~

Con Docker usar el servicio analysis del [README](../README.md). Antes de cambiar de corte usar un directorio de trabajo nuevo para evitar mezclar versiones de caché. Los textos del informe y las pruebas son específicos de esta instantánea. Si las fuentes cambian, revisar manualmente todas las interpretaciones y los controles antes de volver a publicar.

Los identificadores para enlazar registros y calcular jornadas se procesan solo de forma local. El CSV local usa códigos de observador. La caché técnica de la API contiene identificadores públicos y ubicaciones abiertas y no debe compartirse. La distribución usa únicamente tablas agregadas, polígonos, centros de celdas de campo y mapas derivados. Se excluyen fotos, nombres, puntos de organismos y archivos de extracción. Los derechos originales de cada observación pertenecen a sus autores.
