# Datos

## Fuente

- **Conjunto**: SDG Indicator 11.7.1: Urban Public Space, Availability and Access, 2023 Release. Versión 2023.00.
- **Productor**: CIESIN (Center for International Earth Science Information Network), Columbia University.
- **Distribuidor**: NASA SEDAC (Socioeconomic Data and Applications Center).
- **DOI**: https://doi.org/10.7927/eavc-4k45
- **Documentación oficial**: https://sedac.ciesin.columbia.edu/downloads/docs/sdgi/sdgi-2023-release-documentation.pdf (copia local: `data/documentacion/sdgi-2023-release-documentation.pdf`, 24 páginas, revisión del 20 de julio de 2023). DOI de la documentación: https://doi.org/10.7927/zc4h-hh18 (p. 1).
- **Archivo**: `sdgi-11-7-1-urban-public-space-availability-access-2023-table.csv` (2 608 843 bytes).
- **Método de obtención**: descarga manual desde NASA Earthdata Search, con una cuenta gratuita.
- **Fecha de descarga**: 17 de diciembre de 2026.

## Licencia y atribución

**CC BY 4.0**: se puede compartir y adaptar, siempre con atribución. Toda tabla, gráfico y la página publicada deben llevar esta cita:

> CIESIN (Columbia University). 2023. SDG Indicator 11.7.1: Urban Public Space, Availability and Access, 2023 Release. Palisades, NY: NASA SEDAC. https://doi.org/10.7927/eavc-4k45. Accedido el 17 de diciembre de 2026.

**Acceso**: descargar el archivo requiere una cuenta gratuita de NASA Earthdata, así que no se puede bajar con un script sin iniciar sesión. Por eso el CSV original se guarda en `data/raw/`; la licencia CC BY 4.0 permite redistribuirlo con atribución. El archivo no contiene datos personales: solo hay agregados por centro urbano.

## Diccionario de variables

Una fila = un centro urbano. Las definiciones vienen del *Codebook for SDG Indicator 11.7.1* de la documentación oficial (`data/documentacion/sdgi-2023-release-documentation.pdf`), **pp. 17–18**. Se copian en inglés tal como figuran y se traducen al lado. Las columnas que el codebook no describe quedan como **no documentado**.

Nota del codebook (p. 17): `CTR_MN_ISO`, `CTR_MN_NM`, `UC_NM_MN` y `UC_NM_LST` "come directly from the GHS Urban Center Database 2015 (UCDB) data set".

| Variable | Tipo | Definición del codebook (pp. 17–18) | En español | Unidad | Observado en el CSV |
| --- | --- | --- | --- | --- | --- |
| `OID_` | entero | **No documentado** | — | — | Único en el archivo (comprobado); se usa como clave |
| `CTR_MN_ISO` | texto | International Standards Organization (ISO) unique three-letter country or area code | Código ISO único de tres letras del país o área | — | 182 códigos distintos |
| `CTR_MN_NM` | texto | Country name | Nombre del país | — | En inglés |
| `UC_NM_MN` | texto | Primary name of the urban center | Nombre principal del centro urbano | — | `N/A` = centro sin nombre (873 filas) |
| `UC_NM_LST` | texto | Other urban centers included in polygon | Otros centros urbanos incluidos en el polígono | — | `-` cuando no hay otros |
| `AREA` | decimal | Total area of urban center in square kilometers | Área total del centro urbano | km² (codebook) | — |
| `AREA_PS` | decimal | Total combined area of OPS and roads in urban center in square kilometers | Área combinada de espacio abierto público (OPS) y calles en el centro urbano | km² (codebook) | — |
| `SDG1171pct` | decimal | Percent of urban center that is open space (OPS and roads) for public use | Porcentaje del centro urbano que es espacio abierto (OPS y calles) de uso público (**disponibilidad**) | % (codebook) | — |
| `Total_POP` | decimal | Total population of urban center | Población total del centro urbano | personas (el codebook no da unidad explícita) | Con decimales: es una estimación modelada (WorldPop 2020, p. 4–5) |
| `Access_POP` | decimal | Population within 400 meters of an OPS polygon | Población a menos de 400 m de un polígono de espacio abierto público | personas (el codebook no da unidad explícita) | — |
| `Pct_Access` | decimal | Percent of Population within 400 meters of an OPS polygon | Porcentaje de la población a menos de 400 m de un polígono de espacio abierto público (**acceso**) | % (codebook) | — |
| `Shape_Length` | decimal | **No documentado** | — | no documentada | Parece un atributo SIG de la geometría (sin confirmar) |
| `Shape_Area` | decimal | **No documentado** | — | no documentada | Parece un atributo SIG de la geometría (sin confirmar) |

OPS = *Open Public Space* (espacio abierto público). Qué etiquetas de OpenStreetMap cuentan como OPS y como calles: tabla 4, p. 11.

### Códigos de error

Según el *Codebook for SDG Indicator Error Codes* (documentación, **p. 12**; la p. 11 indica que marcan las unidades donde el indicador no se pudo calcular):

| Código | Descripción en la documentación (p. 12) | En español | Filas en este CSV |
| --- | --- | --- | --- |
| `-9997` | Population Percent Error Greater than 5 %. The indicator is not reported for these units | Error porcentual de población mayor al 5 %; el indicador no se reporta | 0 |
| `-9998` | There is a population value of zero in the denominator therefore the indicator could not be computed. | Población cero en el denominador; el indicador no se pudo calcular | 0 |
| `-9999` | Indicator could not be computed due to missing input data or inaccurate numerator. The latter will be remedied in a future version of the data set. | No se pudo calcular por falta de datos de entrada o por un numerador inexacto (lo segundo se corregirá en una versión futura) | Sí (ver tabla de faltantes) |

**En este CSV solo aparece `-9999`.** Se comprobó con pandas el 18 de diciembre de 2026: `-9997` y `-9998` no aparecen en ninguna columna, y no hay otros valores negativos. Un `-9999` en `Pct_Access` significa que el acceso no se pudo calcular; **no** significa que la ciudad no tenga espacio público.

**Cobertura según la documentación**: "SDG indicator 11.7.1 was computed for 8,873 urban centers across 180 countries" (pp. 3 y 17). Coincide con las filas del CSV que tienen ambas medidas válidas: 8 873 ciudades de 180 países. El CSV completo tiene 13 135 filas de 182 países; las demás tienen algún `-9999`.

### Insumos del dataset (documentación)

| Insumo | Detalle | Página |
| --- | --- | --- |
| OpenStreetMap | Calles y espacios públicos; descargado el 3/31/2022 (31 de marzo de 2022) desde osmdata.xyz | p. 5; tabla 1, p. 6 |
| WorldPop | Unconstrained Individual Countries 2020 UN Adjusted, 100 m de resolución; año 2020 | pp. 4–5; tabla 1, p. 6 |
| GHS-UCDB R2019A | Límites de los centros urbanos; *time frame* 2015 | p. 4; tabla 1, p. 6; p. 17 |
| Ancho de calles | Las calles de OSM son líneas; su área se estimó con la base *Regional Median Road Widths*, a partir de la etiqueta `width` de OSM y las regiones de la División de Estadística de la ONU | p. 9; figura 1, p. 10 |

La documentación advierte que la digitalización mundial de OpenStreetMap es incompleta y que su calidad varía entre países y dentro de ellos (sección VI, p. 19). No indica ningún método para agregar los datos por país.

## Perfil del archivo crudo

Comprobado con pandas 3.1.1 el 18 de diciembre de 2026.

- **13 135 filas, 13 columnas, 182 países.** `OID_` es único.
- **Faltantes (`-9999`)**:

| Columna | Filas con `-9999` |
| --- | --- |
| `AREA_PS` | 86 |
| `SDG1171pct` | 86 |
| `Total_POP` | 20 |
| `Access_POP` | 4 262 |
| `Pct_Access` | 4 262 |

- **Filas con cada medida**: `SDG1171pct` válido en 13 049; `Pct_Access` válido en 8 873; ambas en 8 873 (toda fila con acceso también tiene disponibilidad).
- **Sesgo de los faltantes de acceso**: la mediana de población de las ciudades sin `Pct_Access` es ~15 840 habitantes, frente a ~72 655 en las que sí lo tienen. Faltan sobre todo ciudades pequeñas.
- **Rangos (sin `-9999`)**:

| Variable | Mínimo | Mediana | Máximo |
| --- | --- | --- | --- |
| `SDG1171pct` | 0,002 | 6,797 | 100,0 |
| `Pct_Access` | 0,0 | 36,796 | 100,0 |
| `AREA` (km²) | 0,993 | 17,915 | 6 591,044 |
| `AREA_PS` (km²) | 0,0 | 1,176 | 1 658,687 |
| `Total_POP` | 3,1 | 47 924,5 | 45 546 814,4 |

## Problemas de calidad detectados

1. **`-9999` como faltante** en cinco columnas (tabla anterior).
2. **`N/A` leído como nulo**: pandas convierte `N/A` en `UC_NM_MN` en nulo por defecto (873 filas). En este dataset `N/A` significa "centro sin nombre", no un dato perdido.
3. **Porcentajes apenas mayores a 100**: 5 valores de `SDG1171pct` (hasta 100,0000019) y 1 de `Pct_Access` (100,00000000000004). Hay 5 filas con `AREA_PS` > `AREA` y 1 con `Access_POP` > `Total_POP`, por el mismo motivo.
4. **Nombres repetidos**: sin contar los centros sin nombre (`N/A`), hay **227** combinaciones país + nombre repetidas, que abarcan **480** filas, es decir, **253** filas extra respecto de la primera aparición. El nombre no sirve como clave; se usa `OID_`.
   - *Corrección (2026-12-18)*: una versión anterior de este archivo decía "1 090 filas". Esa cifra estaba mal porque pandas leyó `N/A` como `NaN` y el filtro `!= "N/A"` no excluyó nada. Así se contaron como duplicados 837 centros sin nombre (873 centros sin nombre menos 36 países, uno por país). 253 + 837 = 1 090.
5. **Poblaciones muy pequeñas**: hay centros con muy pocos habitantes (mínimo 3,1). La documentación no lo comenta (revisada el 2026-12-18).
6. **Población decimal**: las poblaciones son estimaciones modeladas, por eso tienen decimales.

## Reglas de limpieza

1. Leer el CSV con `keep_default_na=False` (o con `na_values` explícitos) para que `N/A` quede como texto, y convertir `UC_NM_MN == "N/A"` en `"Sin nombre"`.
2. Reemplazar `-9999` por `NaN` en todas las columnas numéricas.
3. Recortar `SDG1171pct` y `Pct_Access` al rango [0, 100]. Recortar `AREA_PS` a `AREA` y `Access_POP` a `Total_POP` cuando los superen.
4. Crear las columnas booleanas `tiene_disponibilidad` y `tiene_acceso`.
5. **No eliminar filas.** Cada análisis filtra según la medida que necesita y reporta cuántas ciudades usó.
6. Guardar el resultado en `data/clean/ciudades.csv` y no editar nunca `data/raw/`.

## Registros antes y después de la limpieza

No se elimina ninguna fila. Cada medida usa las filas que tienen su valor válido.

| Conjunto | Registros | Uso | Verificado |
| --- | --- | --- | --- |
| En bruto (`data/raw/`) | 13 135 | Punto de partida | Sí (2026-12-18) |
| Limpio (`data/clean/ciudades.csv`) | 13 135 | Todas las filas, con faltantes marcados | Sí (2026-12-18) |
| Con disponibilidad válida (`SDG1171pct`) | 13 049 | P1 (disponibilidad) | Sí (2026-12-18) |
| Con acceso válido (`Pct_Access`) | 8 873 | P1 (acceso) | Sí (2026-12-18) |
| Con ambas medidas válidas | 8 873 | P2, P3 y P4 | Sí (2026-12-18) |

Generada por `analysis/02_limpiar.py` en `outputs/limpieza_registros.csv`. Los valores que modificó cada regla están en `outputs/limpieza_cambios.csv`.

**Coherencia interna (comprobada):** en las 8 873 filas con ambas medidas, `SDG1171pct` coincide con `AREA_PS / AREA × 100` y `Pct_Access` coincide con `Access_POP / Total_POP × 100` (diferencia máxima < 0,000001). Por eso la agregación por país con sumas de P3 es coherente con los porcentajes de cada ciudad. Ninguna fila con ambas medidas tiene `Total_POP` faltante.
