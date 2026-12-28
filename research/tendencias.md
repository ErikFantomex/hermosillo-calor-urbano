# Cómo interpretar los registros de Naturalista

Cada punto público se asignó a un polígono. La pertenencia al proyecto de colección de Cerro Johnson se audita por separado. Una observación en el sitio puede proceder de cualquier visitante y no demuestra una jornada de Caminantes del Desierto.

Para reconstruir las tablas tras la extracción local, ejecutar `python src/bio_tendencias.py`. Las tablas no contienen coordenadas individuales ni identidades de observadores.

`bio_resumen.csv` distingue los dos polígonos del subconjunto vinculado al [proyecto 19389](https://www.inaturalist.org/projects/19389). No se deben sumar estas tres filas. `bio_proyecto.csv` repite las comparaciones de periodos limitándose al proyecto de colección.

## Riqueza de especies y esfuerzo de observación

- La muestra principal exige grado de investigación, ausencia de la marca de cautiverio o cultivo e identificación a nivel de especie o inferior agregada a la especie. El [control de calidad de Naturalista](https://help.inaturalist.org/en/support/solutions/articles/151000169936) no sustituye un muestreo ecológico. La exclusión de cultivos impide usar estas cifras como censo de árboles plantados.
- Una jornada representa una persona en una fecha y un sitio. Varias fotos no añaden jornadas. Una incidencia representa una especie distinta por jornada. La riqueza cuenta especies diferentes de cualquier grupo, sin sumar dos veces las subespecies.
- `bio_anual.csv` distingue años sin muestra elegible (riqueza vacía) y jornadas con muestra pero sin detecciones del grupo (cero). `bio_periodos.csv` compara 2013–2018 con 2020–2026, excluyendo la transición de 2019 en Yáñez. El segundo contraste compara trienios completos, 2020–2022 y 2023–2025. Estas fechas no corresponden a una misma intervención en ambos sitios. El cierre de 2026 es el 27 de diciembre.
- En cada sitio y comparación, para cada mes del calendario se toma el menor número de jornadas de ambos periodos. Si un mes solo se muestreó en uno, se omite de la comparación. La suma de esas cuotas es `jornadas_iguales`. Un contraste con escasos meses en común o muy pocas jornadas solo describe esa pequeña muestra.

La rarefacción calcula el número **esperado** de especies al extraer sin reemplazo ese número de jornadas por mes. Para una especie detectada en *f* de *N* jornadas, la probabilidad de no detectarla en *m* jornadas seleccionadas al azar es C(N−f, m) / C(N, m). Se multiplican las probabilidades de omisión de cada mes. Se resta el producto de uno y se suman esos valores entre las especies. Se excluyen del cálculo los meses sin cuota. El resultado puede contener decimales y queda vacío si no se comparten meses. En la sensibilidad por incidencias se repite el cálculo usando pares especie–jornada en vez de jornadas para reducir la influencia de listas muy largas. Los contrastes se leen dentro de cada sitio y par de periodos.

Las jornadas pueden variar en duración, recorrido, experiencia de la persona, equipo fotográfico y temporada de lluvia. Aunque se igualen los tamaños muestrales, se desconoce la probabilidad de detección de cada especie. La evidencia describe la riqueza registrada. No permite estimar por sí sola la riqueza real o atribuir un cambio a la reforestación.

## Polinizadores potenciales y zacate buffel

`bio_grupos.csv` desglosa los registros según el identificador taxonómico o sus ancestros. Se consideran cuatro grupos de visitantes florales potenciales, las [abejas](https://www.inaturalist.org/taxa/630955), las [mariposas Papilionoidea](https://www.inaturalist.org/taxa/47224), los [sírfidos](https://www.inaturalist.org/taxa/49995) y los [colibríes](https://www.inaturalist.org/taxa/5562). La fila «potenciales» es su unión. Observar dos grupos en una misma jornada cuenta una vez en la unión. La lista no abarca todos los polinizadores. La foto de un organismo no demuestra visita floral, transferencia de polen, colonización ni recuperación.

El [buffel (*Cenchrus ciliaris*)](https://www.inaturalist.org/taxa/199408) se identifica por el taxón 199408, que Naturalista también devuelve al buscar el sinónimo *Pennisetum ciliare*. Su presencia registrada no mide cobertura o densidad. Para evaluar control se requieren transectos fijos antes y después del deshierbe, con puntos de referencia no intervenidos y visitas comparables tras las lluvias.

Los porcentajes de jornadas con detección dividen las jornadas con al menos un registro elegible de ese grupo entre todas las jornadas con registros elegibles en el sitio y periodo. Son proporciones de reportes, no tasas de ocupación o abundancia. Los registros silvestres pendientes de identificación se muestran aparte y no aumentan la muestra principal.

Para medir concentración del muestreo, `registros_dos_fechas_mas_activas` suma las observaciones elegibles de las dos fechas con más reportes del grupo en cada periodo, contando todas las personas. En Cerro Johnson, 71 de 96 registros elegibles de buffel se concentraron en solo dos fechas de julio de 2024. Un reporte pendiente en 2026 requiere confirmación antes de contabilizarlo como detección de grado de investigación.
