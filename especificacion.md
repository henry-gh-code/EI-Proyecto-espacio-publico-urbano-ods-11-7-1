# Especificación del proyecto

## Pregunta principal

¿Cuánto espacio público (calles y espacios abiertos) tienen las ciudades del mundo, y **cambia esa imagen según cómo se mida**?

Se comparan dos medidas del indicador ODS 11.7.1:

- **Disponibilidad**: porcentaje del área del centro urbano que es espacio abierto y calles de uso público (`SDG1171pct`).
- **Acceso**: porcentaje de la población que vive a menos de 400 m de un espacio público abierto (`Pct_Access`).

## Usuario y decisión que apoya

- **Usuario**: personas que planifican y gestionan ciudades.
- **Decisión**: saber si una ciudad o un país "va bien" o "va mal" en espacio público depende de la medida que se use, y por lo tanto qué medida conviene mirar (o mirar las dos) antes de priorizar inversión en espacio público.

## Alcance de la primera versión

- **Incluye**: el mundo entero, analizado **por ciudad** (centro urbano) y **por país**. Una sola fuente: CIESIN / NASA SEDAC, versión 2023 (ver `datos.md`).
- **Queda para después**: agrupación por regiones o continentes, otras fuentes de datos, series de tiempo, mapas geográficos con geometrías, modelos predictivos.

## Flujo: entrada → proceso → salida

| Etapa | Entrada | Proceso | Salida |
| --- | --- | --- | --- |
| Obtener | CSV descargado de NASA Earthdata | Copiarlo sin cambios a `data/raw/` | `data/raw/sdgi-11-7-1-urban-public-space-availability-access-2023-table.csv` |
| Limpiar | CSV crudo | Convertir `-9999` a faltante, leer `N/A` como texto (centro sin nombre), recortar valores apenas mayores a 100 (error de redondeo), marcar qué filas tienen cada medida | `data/clean/ciudades.csv` |
| Analizar | `data/clean/ciudades.csv` | Estadísticas descriptivas, correlación, rankings por ciudad y por país | Tablas CSV en `outputs/` |
| Visualizar | Tablas de `outputs/` | Gráficos Plotly, uno por pregunta | HTML/PNG en `outputs/` |
| Publicar | Gráficos de `outputs/` | Página estática | `docs/index.html` en GitHub Pages, Vercel o Netlify |

## Preguntas de análisis

| # | Pregunta | Cálculo | Gráfico |
| --- | --- | --- | --- |
| P1 | ¿Cuánto espacio público tienen las ciudades del mundo? | Mediana, cuartiles y rango de `SDG1171pct` y de `Pct_Access` por ciudad. Número de ciudades con dato en cada medida. | Dos histogramas (uno por medida) con la mediana marcada |
| P2 | ¿Las dos medidas cuentan la misma historia a nivel ciudad? | Correlación de Spearman entre `SDG1171pct` y `Pct_Access` (solo ciudades con ambas). Cuántas ciudades están en el cuartil superior de una medida y en el inferior de la otra. | Dispersión: `SDG1171pct` (x) vs `Pct_Access` (y), tamaño del punto = población, con cuadrantes por medianas |
| P3 | ¿Cambia el ranking de países según la medida? | Por país, usando **las mismas ciudades en las dos medidas** (solo las que tienen ambas válidas): disponibilidad = Σ`AREA_PS` / Σ`AREA` × 100; acceso = Σ`Access_POP` / Σ`Total_POP` × 100. Posición de cada país en ambos rankings y diferencia de posiciones. Solo países con **al menos 10 ciudades** con ambas medidas. | Gráfico de pesas (*dumbbell*) o de pendiente con los países que más cambian de posición |
| P4 | ¿Depende la imagen del tamaño de la ciudad? | Mediana de cada medida por grupo de tamaño de población (< 50 mil, 50 mil – 300 mil, 300 mil – 1 millón, > 1 millón; aprobados por la persona usuaria). Se conservan los centros muy pequeños: excluir los de < 1 000 habitantes cambia las medianas como máximo 0,12 pp | Barras agrupadas: mediana de cada medida por grupo de tamaño |

## Supuestos y decisiones

- La clave única de cada fila es `OID_`. Los nombres de ciudad **no** son únicos: 227 nombres se repiten dentro de un mismo país (480 filas) y hay 873 centros sin nombre.
- Los agregados por país se calculan a partir de sumas (áreas y poblaciones), **no** promediando porcentajes de ciudades.
- En P3 cada país se calcula con las mismas ciudades en ambas medidas (solo las que tienen las dos válidas) y entra al ranking solo si tiene **al menos 10** de esas ciudades. Decisión de la persona usuaria (2026-12-18).
- A falta de una regla oficial distinta en la documentación, los valores de porcentaje entre 100 y 100,000002 se tratan como 100 (son errores de redondeo).
- Los centros sin nombre se conservan en los cálculos y se muestran como "Sin nombre (país)" en los gráficos.
- Faltan datos de acceso en un tercio de las ciudades, sobre todo en las pequeñas. Toda comparación entre las dos medidas debe usar las mismas ciudades y mencionar este sesgo.

## Criterios de aceptación

| Etapa | Comprobación | Resultado esperado | Estado |
| --- | --- | --- | --- |
| Obtener | El CSV en `data/raw/` es idéntico al descargado | 13 135 filas, 13 columnas, mismo hash que el original | Cumplido (2026-12-18) |
| Limpiar | No quedan `-9999` en ninguna columna numérica | 0 | Cumplido (2026-12-18) |
| Limpiar | `OID_` sin duplicados | 0 duplicados | Cumplido (2026-12-18) |
| Limpiar | Filas antes y después | 13 135 → 13 135 (no se eliminan filas; los faltantes se marcan) | Cumplido (2026-12-18) |
| Limpiar | Porcentajes en rango | `SDG1171pct` y `Pct_Access` entre 0 y 100 | Cumplido (2026-12-18) |
| Limpiar | Centros sin nombre conservados | 873 filas con nombre "Sin nombre", no eliminadas | Cumplido (2026-12-18) |
| Analizar | Conteos de base informados | Ciudades con `SDG1171pct` (13 049), con `Pct_Access` (8 873), con ambas (8 873) | Cumplido (2026-12-18) |
| Analizar | Cada pregunta P1–P4 tiene su tabla en `outputs/` | Al menos una tabla CSV por pregunta | Cumplido (2026-12-18). Cifras verificadas por la persona usuaria con apoyo de Claude en una conversación de chat aparte (distinta de Claude Code): recalculó P1 a P4 con una copia del CSV y todas coincidieron |
| Visualizar | Cada gráfico tiene título, ejes con unidad y fuente | 4 gráficos con la cita de CIESIN / NASA SEDAC | Cumplido y revisado por la persona usuaria (2026-12-18) |
| Publicar | La página solo muestra lo generado en `outputs/` | Sin cifras escritas a mano | Cumplido (2026-12-18): la página se genera con `05_pagina.py` a partir de `data/clean/` y `outputs/`, y la persona usuaria la publicó en GitHub Pages. Cifras de la página comprobadas contra el CSV original por la persona usuaria, con apoyo de Claude en una conversación de chat aparte (distinta de Claude Code), el 18/12/2026: todas coincidieron. La persona usuaria revisó la página publicada |
| Publicar | La página carga en la URL pública | URL real comprobada en el navegador | Cumplido: la persona usuaria comprobó que https://henry-gh-code.github.io/EI-Proyecto-espacio-publico-urbano-ods-11-7-1/ carga, en una ventana de incógnito, el 18/12/2026 |
