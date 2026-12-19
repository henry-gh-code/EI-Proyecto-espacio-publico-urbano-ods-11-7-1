# Memoria del proyecto

## Estado actual

**Las cinco etapas están completadas (Obtener, Limpiar, Analizar, Visualizar y Publicar).** La página está publicada en GitHub Pages: https://henry-gh-code.github.io/EI-Proyecto-espacio-publico-urbano-ods-11-7-1/ (repositorio: https://github.com/henry-gh-code/EI-Proyecto-espacio-publico-urbano-ods-11-7-1/). La persona usuaria creó el repositorio y subió el proyecto con GitHub Desktop, y comprobó la URL pública en una ventana de incógnito el 18/12/2026.

- Estructura: `data/raw/`, `data/clean/`, `data/documentacion/`, `analysis/`, `outputs/`, `docs/` (`index.html`, `assets/plotly.min.js`, `.nojekyll`), `README.md`, `requirements.txt`.
- CSV original copiado sin cambios a `data/raw/`. La copia de la raíz del proyecto sigue en la carpeta local, pero `.gitignore` la excluye del repositorio.
- Datos limpios en `data/clean/ciudades.csv` (13 135 filas, 16 columnas: las 13 originales más `tiene_disponibilidad`, `tiene_acceso` y `tiene_ambas`).
- Entorno: Python 3.15.2, pandas 3.1.1, Plotly 7.2.0 (instalado el 2026-12-18 con `requirements.txt`). Node.js 26.15.1 y Git 2.56.1 instalados. La carpeta es un repositorio Git (creado por la persona usuaria con GitHub Desktop), con remoto `origin` en GitHub.
- Después de la primera subida (commit "Primera versión del proyecto") se modificaron `README.md`, `especificacion.md` y `memory.md` (URL pública, insumos, limitaciones y verificación). Para que aparezcan en GitHub, la persona usuaria debe subirlos con GitHub Desktop.

**Cómo reproducir:**

```
pip install -r requirements.txt
python analysis/01_obtener.py
python analysis/02_limpiar.py
python analysis/03_analizar.py
python analysis/04_visualizar.py
python analysis/05_pagina.py
```

Ver la página en local: `python -m http.server 8000 --directory docs` y abrir http://localhost:8000.

kaleido 1.5.2 (exportación PNG) instalado y agregado a `requirements.txt` con aprobación de la persona usuaria; usa el Google Chrome instalado en el equipo.

Spearman se calcula como Pearson sobre rangos promedio (equivale exactamente a Spearman), para no depender de SciPy, que no está instalado.

## Decisiones confirmadas

| Fecha | Decisión |
| --- | --- |
| 2026-12-18 | Pregunta: cuánto espacio público tienen las ciudades del mundo y si la imagen cambia entre disponibilidad (`SDG1171pct`) y acceso a 400 m (`Pct_Access`). |
| 2026-12-18 | Usuario: personas que planifican y gestionan ciudades. |
| 2026-12-18 | Alcance: mundo entero, por ciudad y por país. Sin regiones ni otras fuentes. |
| 2026-12-18 | Fuente única: CIESIN / NASA SEDAC, SDG 11.7.1, versión 2023.00, CC BY 4.0, descargada el 2026-12-17. |
| 2026-12-18 | Lenguaje: Python con pandas y Plotly. |
| 2026-12-18 | **Decisión de la persona usuaria**: en P3, cada país se calcula con las mismas ciudades en las dos medidas (solo las que tienen ambas válidas) y entra al ranking solo si tiene al menos 10 de esas ciudades. Reemplaza la propuesta anterior de un mínimo de 5. |
| 2026-12-18 | Limpieza: no se elimina ninguna fila; `-9999` → `NaN`; `N/A` → "Sin nombre"; porcentajes recortados a [0, 100]; `AREA_PS` ≤ `AREA` y `Access_POP` ≤ `Total_POP`. |

| 2026-12-18 | **Decisión de la persona usuaria**: grupos de tamaño para P4: < 50 mil, 50 mil – 300 mil, 300 mil – 1 millón, > 1 millón de habitantes. Intervalos cerrados por la izquierda: 50 000 cae en "50 mil – 300 mil" y 1 000 000 en "> 1 millón". |
| 2026-12-18 | **Decisión de la persona usuaria**: conservar los centros de población muy pequeña, sin filtrarlos. **Limitación**: algunos centros tienen muy pocos habitantes estimados (mínimo 3,1). Excluir los 437 centros con menos de 1 000 habitantes casi no cambia las medianas: la mayor diferencia es +0,12 puntos porcentuales en disponibilidad (de 6,797 % a 6,916 %), y en acceso es +0,03 (de 36,796 % a 36,826 %). Comprobado en `outputs/sensibilidad_poblacion_pequena.csv`. |

| 2026-12-18 | **Regla de la persona usuaria para el resto del proyecto**: si el agente necesita una herramienta, librería o programa que no está en `requirements.txt` (por ejemplo SciPy o kaleido), no toma un camino alternativo por su cuenta ni lo instala. Se detiene, explica qué necesita, para qué y qué alternativa habría, y espera la respuesta. Registrada en `AGENTS.md`. Motivo: la decisión de calcular Spearman sin SciPy se tomó sin consultar. |

| 2026-12-18 | **Decisión de la persona usuaria**: la plataforma de publicación es **GitHub Pages**, desde la carpeta `docs/` de la rama `main`, porque el enunciado ya exige un repositorio en GitHub. La persona usuaria crea la cuenta y el repositorio, inicia sesión y sube los archivos con GitHub Desktop. El agente no usa sus credenciales ni sube nada. |
| 2026-12-18 | **Decisión de la persona usuaria**: no incluir su correo ni rutas personales de su computadora en ningún archivo. El agente no escribe su nombre completo; si hace falta, lo agrega la persona usuaria. |

## Decisiones propuestas (por confirmar)

- Ninguna pendiente.

## Comprobaciones ejecutadas

| Etapa | Comprobación | Resultado | Estado |
| --- | --- | --- | --- |
| Obtener | Copia en `data/raw/` idéntica al original | SHA-256 `2ab18e9d…10162cb82` en ambos; 2 608 843 bytes | OK |
| Obtener | Filas, columnas y países | 13 135 filas, 13 columnas (nombres esperados), 182 países | OK |
| Obtener | `OID_` único | Sí | OK |
| Obtener | Conteo de `-9999` | `AREA_PS` 86, `SDG1171pct` 86, `Total_POP` 20, `Access_POP` 4 262, `Pct_Access` 4 262 | OK, coincide con `datos.md` |
| Obtener | Nombres repetidos dentro de un país (sin `N/A`) | 227 combinaciones, 480 filas, 253 filas extra | OK, coincide con el cálculo de la persona usuaria |
| Limpiar | Filas antes → después | 13 135 → 13 135 | OK |
| Limpiar | Sin `-9999` en columnas numéricas | 0 | OK |
| Limpiar | `OID_` sin duplicados | 0 | OK |
| Limpiar | Porcentajes en [0, 100] | Sí, tras recortar 5 valores de `SDG1171pct` y 1 de `Pct_Access` | OK |
| Limpiar | `AREA_PS` ≤ `AREA` y `Access_POP` ≤ `Total_POP` | Sí, tras recortar 5 y 1 valores | OK |
| Limpiar | "Sin nombre" conservados | 873; ningún nombre nulo | OK |
| Limpiar | Registros por medida | Disponibilidad 13 049; acceso 8 873; ambas 8 873 | OK |
| Limpiar | Coherencia interna | `SDG1171pct` = `AREA_PS/AREA×100` y `Pct_Access` = `Access_POP/Total_POP×100` (diferencia < 0,000001) | OK |

| Analizar | Conteos de base | Disponibilidad 13 049; acceso 8 873; ambas 8 873 | OK |
| Analizar | Tabla por pregunta en `outputs/` | P1: 1 tabla; P2: 5; P3: 3; P4: 2; sensibilidad: 1 | OK |
| Analizar | Cruce de cuartiles y cuadrantes suman el total | 8 873 en ambos | OK |
| Analizar | P3 con mismas ciudades y mínimo 10 | 98 países, 8 540 ciudades | OK |
| Analizar | Verificación externa de las cifras | La persona usuaria, con apoyo de Claude en una conversación de chat aparte (distinta de Claude Code), recalculó P1 a P4 con una copia del CSV (incluido Spearman 0,718); todas las cifras coincidieron | OK (informado por la persona usuaria) |

Salidas de la limpieza: `outputs/limpieza_registros.csv` y `outputs/limpieza_cambios.csv`.

| Visualizar | Un gráfico por pregunta, en HTML y PNG | `p1_histogramas`, `p2_dispersion`, `p3_ranking_paises`, `p4_tamano_ciudad` (.html y .png) | OK |
| Visualizar | Título, ejes con unidad, n y fuente con licencia en cada gráfico | Presentes en los 4; revisado visualmente en los PNG | OK |
| Visualizar | Cifras leídas de `data/clean/` y `outputs/`, no escritas a mano | Todas las cifras de títulos, subtítulos y anotaciones vienen de los CSV | OK |

| Publicar | `docs/index.html` generado por `05_pagina.py` | 0,9 MB; los 4 gráficos se dibujan; sin errores en la consola del navegador | OK |
| Publicar | Cifras del texto leídas de los CSV | Todas desde `data/clean/` y `outputs/`. El script comprueba con `assert` las dos afirmaciones de tendencia: que las medianas de P4 crecen con el tamaño y que la mediana de P1 sube en las ciudades con ambas medidas. Además, la persona usuaria comprobó las cifras de la página contra el CSV original con apoyo de Claude en una conversación de chat aparte (distinta de Claude Code), el 18/12/2026: todas coincidieron. La persona usuaria revisó la página publicada | OK (verificado por la persona usuaria) |
| Publicar | Sin recursos externos | Ningún `src` externo; Plotly.js local en `docs/assets/`. Solo hay enlaces (`href`) al DOI y a la licencia | OK |
| Publicar | Celular (375 px) | La página no se desborda; cada gráfico se desliza dentro de su recuadro y tiene una tabla de datos desplegable | OK |
| Publicar | Sin datos personales | Búsqueda de correo y rutas personales en todos los archivos del proyecto: 0 coincidencias | OK |
| Publicar | Cambios desde la documentación oficial (2026-12-18) | Cabecera "Edición 2023"; insumos en la sección de fuente; 4 limitaciones nuevas o ampliadas; texto de P3 con 84 = 82 + 2 y 11 países con 10 a 13 ciudades. Cada dato tomado del PDF lleva su página. Los números de P3 se calculan en `05_pagina.py` con `assert` (84 = 82 + 2 = 182 − 98). Página revisada en el navegador: 4 gráficos, 0 errores de consola | OK |
| Publicar | Códigos de error de la documentación en el CSV | `-9997`: 0; `-9998`: 0; otros negativos distintos de `-9999`: 0 | OK |
| Publicar | Cobertura declarada en la documentación (8 873 centros urbanos en 180 países, pp. 3 y 17) | Coincide con las ciudades con ambas medidas: 8 873 en 180 países | OK |
| Publicar | La página carga en la URL pública | https://henry-gh-code.github.io/EI-Proyecto-espacio-publico-urbano-ods-11-7-1/ carga; comprobado por la persona usuaria en una ventana de incógnito el 18/12/2026 | OK (verificado por la persona usuaria) |

Publicación en GitHub Pages hecha por la persona usuaria (rama `main`, carpeta `/docs`) y comprobada por ella en la URL pública el 18/12/2026.

**Decisiones de construcción de la página (tomadas por la IA; la página con estas decisiones fue publicada por la persona usuaria):**
- Los gráficos se insertan en la página a partir de los HTML de `outputs/`, quitando la referencia a Plotly.js en internet (`cdn.plot.ly`); Plotly.js se copia desde el paquete `plotly` instalado. Los HTML de `outputs/` siguen cargando Plotly.js desde internet si se abren sueltos.
- Los gráficos mantienen su ancho de 1 200 px. En pantallas angostas se deslizan en horizontal; cada uno tiene una tabla desplegable con sus datos.
- `.gitignore` excluye la copia del CSV en la raíz (el archivo del proyecto es `data/raw/`), `.claude/settings.local.json` y `.claude/launch.json` (servidor local de vista previa). La skill en `.claude/skills/` sí se incluye.
- Se agrega `docs/.nojekyll` para que GitHub Pages sirva los archivos tal cual.

**Decisiones de diseño de los gráficos (propuestas por la IA; aprobadas por la persona usuaria el 2026-12-18):**
- Colores fijos en los 4 gráficos: disponibilidad = azul `#257de0`, acceso = naranja `#f47230` (paleta validada para daltonismo).
- P1: histogramas con intervalos de 2,5 pp, cada uno con su propio n (13 049 y 8 873).
- P2: eje x lineal de 0 a 100 (con escala logarítmica se perdían las ciudades con 0 %); el tamaño del punto es proporcional a la raíz de la población.
- P3: se muestran los 15 países que más cambian de puesto, no los 98. Los nombres de los países están en inglés, como en el dataset.
- Formato numérico en español: coma decimal y espacio como separador de miles.

**Ajustes de texto pedidos por la persona usuaria (2026-12-18), aplicados y regenerados:**
1. P1, subtítulo: redacción neutral, sin "poco". Dice que la mediana de disponibilidad es 6,8 % del área urbana (leída de `p1_resumen_medidas.csv`) y que el acceso varía mucho entre ciudades.
2. P4, título: "tienen" → "tienden a tener".
3. P3, subtítulo: se agrega que los países van ordenados de arriba abajo desde el que más mejora hasta el que más cae en puesto al pasar de disponibilidad a acceso (de Filipinas a Angola).

## Resultados del análisis (verificados por la persona usuaria, 2026-12-18)

Todas las cifras salen de `analysis/03_analizar.py` y están en `outputs/`.

**P1 – Cuánto espacio público** (`p1_resumen_medidas.csv`)

| Medida | Conjunto | n | Q1 | Mediana | Q3 |
| --- | --- | --- | --- | --- | --- |
| Disponibilidad | todas las válidas | 13 049 | 3,34 % | 6,80 % | 14,16 % |
| Disponibilidad | con ambas medidas | 8 873 | 5,30 % | 10,27 % | 17,23 % |
| Acceso | con ambas medidas | 8 873 | 15,52 % | 36,80 % | 71,93 % |

- La mediana de disponibilidad sube de 6,80 % a 10,27 % al limitarse a las ciudades con dato de acceso. Las ciudades sin dato de acceso, sobre todo las pequeñas, tienen menos espacio público. Es un sesgo de selección que hay que mencionar.

**P2 – ¿Coinciden las medidas por ciudad?** (`p2_*.csv`)

- Correlación de Spearman 0,718; Pearson 0,652 (n = 8 873). Relación positiva y moderada a fuerte, pero no perfecta.
- Cuartiles: 4 372 ciudades (49,3 %) quedan en el mismo cuartil en ambas medidas. 75 son discordantes extremas: 63 con disponibilidad en Q4 y acceso en Q1, y 12 al revés.
- Cuadrantes por medianas: 21,4 % de las ciudades (1 896) quedan "alta en una, baja en la otra".

**P3 – Ranking de países** (`p3_*.csv`)

- 98 de los 182 países tienen al menos 10 ciudades con ambas medidas (8 540 ciudades). Quedan fuera 84: 82 con 1 a 9 ciudades con ambas medidas y 2 sin ninguna (Jersey y Kosovo). 11 países entran con solo 10 a 13 ciudades, así que su puesto es más inestable. (Antes decía "82 países quedan fuera": contaba solo los 180 países con al menos una ciudad con ambas medidas. Corregido el 2026-12-18.)
- Spearman entre los porcentajes de los países: 0,710. Mediana del cambio absoluto: 11 puestos.
- Los que más bajan con la medida de acceso: Angola (27 → 96), Chad (29 → 94), R. D. del Congo (18 → 81), República del Congo (7 → 65), Sudán (50 → 97).
- Los que más suben: Filipinas (81 → 42), Tayikistán (91 → 53).

**P4 – Tamaño de la ciudad** (`p4_*.csv`)

| Grupo | n | Mediana disponibilidad | Mediana acceso | Cobertura del dato de acceso |
| --- | --- | --- | --- | --- |
| < 50 mil | 3 110 | 8,32 % | 26,14 % | 46,4 % |
| 50 mil – 300 mil | 4 509 | 11,09 % | 41,92 % | 87,7 % |
| 300 mil – 1 millón | 844 | 13,70 % | 49,18 % | 98,9 % |
| > 1 millón | 410 | 15,81 % | 57,06 % | 99,8 % |

- Las dos medidas crecen con el tamaño de la ciudad. En las ciudades de < 50 mil habitantes, más de la mitad no tiene dato de acceso.

## Preguntas abiertas

- ~~Confirmar en la documentación el significado de las columnas~~ **Resuelto (2026-12-18)**: el codebook (pp. 17–18) define 10 columnas; están en `datos.md`. `OID_`, `Shape_Length` y `Shape_Area` no están documentadas. El codebook no da una unidad explícita para `Total_POP` y `Access_POP`.
- ~~¿La documentación recomienda cómo agregar por país?~~ **Resuelto (2026-12-18)**: la documentación no indica ningún método para agregar el indicador 11.7.1 por país (solo describe la suma de unidades subnacionales en los indicadores 7.1.1 y 9.1.1, p. 7). Se mantiene la suma de áreas y poblaciones.
- La documentación oficial en PDF está en `data/documentacion/sdgi-2023-release-documentation.pdf` (movida desde la raíz del proyecto el 2026-12-18, a pedido de la persona usuaria).
## Próximo paso

Subir con GitHub Desktop los cambios de `README.md`, `especificacion.md` y `memory.md` hechos después de la primera subida (a cargo de la persona usuaria).

**Cómo comprobarlo**: en el repositorio de GitHub, el README muestra la URL de la página y del repositorio, y la cifra de 4 262 ciudades sin dato de acceso; la página pública sigue cargando con los 4 gráficos.

## Registro de IA

| Fecha | Qué se pidió | Qué se aceptó o cambió | Cómo se comprobó |
| --- | --- | --- | --- |
| 2026-12-18 | Instalar la skill `inicia-tu-proyecto-datos`, Node.js y Git | Se instalaron Node.js LTS y Git con winget, y la skill en `.claude/skills/` | `node --version`, `git --version` y revisión de los archivos de la skill |
| 2026-12-18 | Perfilar el CSV y redactar la documentación inicial | La persona usuaria corrigió la fuente (CIESIN / NASA SEDAC, no el portal de ONU-Hábitat) y aportó licencia, DOI y unidades | Perfil con pandas; cifras anotadas en `datos.md` |
| 2026-12-18 | Ajustar P3 (mismas ciudades, mínimo 10 por país) | Aceptado tal como lo pidió la persona usuaria; actualizado en `especificacion.md` y aquí | Revisión del texto |
| 2026-12-18 | Agregar a `datos.md` la tabla de registros antes y después de la limpieza | Agregada; luego marcada como verificada con la salida de `02_limpiar.py` | `outputs/limpieza_registros.csv` |
| 2026-12-18 | Explicar la cifra "1 090 nombres repetidos" | **Error de la IA**: pandas leyó `N/A` como `NaN` y el filtro `!= "N/A"` no excluía nada, así que se contaron 837 centros sin nombre como duplicados. La persona usuaria lo detectó; la cifra correcta es 227 / 480 / 253. Corregido en `datos.md` y `especificacion.md` | Script de reproducción y `01_obtener.py`, que leen con `keep_default_na=False` |
| 2026-12-18 | Ejecutar solo las etapas Obtener y Limpiar | `01_obtener.py` y `02_limpiar.py` creados y ejecutados; Plotly instalado | 12 de 12 comprobaciones OK; hash idéntico |
| 2026-12-18 | Aprobar los grupos de P4 y conservar los centros pequeños, con nota de limitación | La persona usuaria afirmó que el filtro de < 1 000 habitantes no cambia las medianas; la IA lo comprobó antes de registrarlo: cambia como máximo 0,12 pp | `outputs/sensibilidad_poblacion_pequena.csv` |
| 2026-12-18 | Etapa Analizar: calcular P1–P4 y detenerse antes de visualizar | `03_analizar.py` creado. Spearman implementado sin SciPy (Pearson sobre rangos), porque SciPy no está instalado | Totales de cruces = 8 873; P3 = 98 países / 8 540 ciudades |
| 2026-12-18 | **Decisión técnica de la IA, tomada sin consultar a la persona usuaria** | Al fallar `Series.corr(method="spearman")` porque SciPy no está instalado, la IA no instaló SciPy y calculó Spearman como Pearson sobre los rangos promedio (`rank(method="average")`), sin preguntar antes. Es matemáticamente equivalente a Spearman, pero debió consultarse. Se aplica en P2 (ciudades) y en P3 (países) | Informado a la persona usuaria después de ejecutar; ver verificación externa en la fila siguiente |
| 2026-12-18 | Verificación externa del análisis (según lo informó la persona usuaria) | La persona usuaria verificó el cálculo con apoyo de Claude en una conversación de chat aparte, distinta de Claude Code, usando una copia del CSV. Recalculó Spearman y obtuvo el mismo resultado, 0,718. En esa misma conversación se recalcularon P1 a P4 (cuartiles, cuadrantes, ranking de 98 países y grupos de tamaño), y todas las cifras coincidieron con las de `outputs/` | Verificación independiente hecha por la persona usuaria fuera de este proyecto; Claude Code no tiene acceso a esa conversación |
| 2026-12-18 | Establecer una regla sobre dependencias que no estén en `requirements.txt` | Regla agregada a `AGENTS.md` y a las decisiones confirmadas de este archivo | Revisión del texto |
| 2026-12-18 | Etapa Visualizar: 4 gráficos Plotly en HTML y PNG | Aplicando la regla de dependencias, la IA se detuvo y preguntó antes de instalar kaleido; la persona usuaria lo aprobó. Se creó `04_visualizar.py`. En la primera versión la fuente quedaba cortada y en P2 las etiquetas de los cuadrantes tapaban puntos; ambas cosas se corrigieron | Revisión visual de los 4 PNG antes y después de corregir |
| 2026-12-18 | Revisión de los gráficos y 3 ajustes de texto (P1, P3, P4) | La persona usuaria aprobó las 4 decisiones de diseño. Se aplicaron los 3 ajustes tal como los pidió; las cifras siguen leyéndose de los CSV | Gráficos regenerados; revisión visual de P1, P3 y P4 |
| 2026-12-18 | Comprobar que la skill no exija datos personales | La skill no lo exige; `archivos-y-traspaso.md` indica no incluir datos personales si el repositorio será público | Búsqueda en los 3 archivos de la skill |
| 2026-12-18 | Construir la página (sin repositorio ni subida), README.md y .gitignore | `05_pagina.py`, `docs/index.html`, `README.md` y `.gitignore` creados. La IA quitó la carga de Plotly.js desde internet y usó la copia local del paquete Plotly. Suavizó una frase de la sección de ética ("y no necesariamente a la gestión local") | Página revisada en el navegador integrado en escritorio y en celular (375 px); 0 errores de consola; búsqueda de datos personales sin coincidencias |
| 2026-12-18 | Leer la documentación oficial (PDF de 24 páginas) y aplicar 5 cambios citando páginas: cabecera, insumos, limitaciones, texto de P3 y diccionario de `datos.md` | Aplicados en `05_pagina.py` y `datos.md`. Los números de P3 (84 = 82 + 2; 11 países con 10 a 13 ciudades) se calculan desde `data/clean/` y `outputs/`. La IA tomó 3 decisiones de redacción: (1) tradujo las etiquetas de OSM de la tabla 4 (forest/wood → bosques, nature_reserve → reservas naturales, scrub/heath → matorral, grassland → pastizales, allotments → huertos, sidewalk → veredas, pedestrian → calles peatonales); (2) quitó "plazas" de la página porque no figura entre las etiquetas de la tabla 4; (3) quitó una explicación propia y sin cálculo sobre por qué el puesto es inestable. Agregó la cita de la documentación con su DOI (p. 1) | DOI y cita comprobados en la p. 1 del PDF después de escribirlos (la IA los había escrito antes de volver a abrir el PDF). `-9997` y `-9998` contados en el CSV crudo: 0. Página regenerada y revisada en el navegador |
| 2026-12-18 | Mover el PDF de documentación a `data/documentacion/` y actualizar referencias | Movido (267 450 bytes). Referencias actualizadas en `datos.md` y `memory.md`. El README solo tenía la URL web: se agregó la ruta de la copia local y la carpeta en la estructura. La página no menciona la ruta del PDF (solo su DOI), así que no hubo que regenerarla | Búsqueda de la ruta anterior en todo el proyecto: 0 coincidencias |
| 2026-12-18 | Actualizar README (edición e insumos, URL de la página y del repositorio, nota sobre datos adaptados, limitaciones) y marcar como verificado el criterio de la URL pública | Aplicado tal como se pidió. La cifra de ciudades sin dato de acceso (4 262 de 13 135, 32,4 %) se calculó desde `data/clean/ciudades.csv`. El criterio de la URL pública se marcó como cumplido en `especificacion.md` y aquí | La comprobación de la URL pública la hizo la persona usuaria en una ventana de incógnito el 18/12/2026; la IA no abrió la URL |
| 2026-12-18 | Actualizar las líneas desactualizadas de `memory.md` y `especificacion.md` | Estado actual (5 etapas completadas, URL publicada, repositorio Git con remoto), estructura de carpetas, nota de publicación, próximo paso y el otro criterio de Publicar en `especificacion.md`. La IA no afirma que la persona usuaria revisara explícitamente la página; registra que la publicó | `git status` y `git remote -v` en la carpeta local (solo lectura): 1 commit, remoto en GitHub, 3 archivos modificados sin subir |
| 2026-12-18 | Verificación externa de las cifras de la página (según lo informó la persona usuaria) | La persona usuaria comprobó las cifras de la página publicada contra el CSV original, con apoyo de Claude en una conversación de chat aparte, distinta de Claude Code; todas coincidieron. También revisó la página publicada. Se anotó en el criterio "La página solo muestra lo generado en `outputs/`" de `especificacion.md` y en la tabla de comprobaciones de este archivo | Verificación independiente hecha por la persona usuaria fuera de este proyecto; Claude Code no tiene acceso a esa conversación |
