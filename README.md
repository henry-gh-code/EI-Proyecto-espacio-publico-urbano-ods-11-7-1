# Espacio público urbano en el mundo: ¿cambia la imagen según cómo se mida?

Proyecto de ciencia de datos sobre el indicador ODS 11.7.1 (espacio público urbano), edición 2023 del dataset (insumos: OpenStreetMap 2022, WorldPop 2020, GHS-UCDB 2015).

## Pregunta

¿Cuánto espacio público (calles y espacios abiertos) tienen las ciudades del mundo, y cambia esa imagen si se mide por:

- **disponibilidad**: porcentaje del área urbana que es espacio abierto y calles de uso público (`SDG1171pct`), o
- **acceso**: porcentaje de la población que vive a menos de 400 m de un espacio público abierto (`Pct_Access`)?

Está pensado para personas que planifican y gestionan ciudades. El análisis abarca el mundo entero, por ciudad y por país, y responde cuatro preguntas:

- **P1:** cuánto espacio público tienen las ciudades;
- **P2:** si las dos medidas coinciden ciudad por ciudad;
- **P3:** si el ranking de países cambia según la medida;
- **P4:** si la imagen depende del tamaño de la ciudad.

**Página publicada:** https://henry-gh-code.github.io/EI-Proyecto-espacio-publico-urbano-ods-11-7-1/

**Repositorio:** https://github.com/henry-gh-code/EI-Proyecto-espacio-publico-urbano-ods-11-7-1/

## Fuente y licencia

CIESIN (Columbia University). 2023. *SDG Indicator 11.7.1: Urban Public Space, Availability and Access, 2023 Release*. Palisades, NY: NASA Socioeconomic Data and Applications Center (SEDAC). https://doi.org/10.7927/eavc-4k45. Accedido el 17 de diciembre de 2026.

- Versión 2023.00, descargada manualmente desde NASA Earthdata Search con una cuenta gratuita.
- Licencia de los datos: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es). Se pueden compartir y adaptar con atribución.
- `data/clean/` contiene una versión adaptada de los datos: se convierte `-9999` en faltante, se conserva `N/A` como "Sin nombre" y se corrigen errores de redondeo. Los datos originales están sin cambios en `data/raw/`.
- Documentación oficial: https://sedac.ciesin.columbia.edu/downloads/docs/sdgi/sdgi-2023-release-documentation.pdf (copia local en [`data/documentacion/sdgi-2023-release-documentation.pdf`](data/documentacion/sdgi-2023-release-documentation.pdf); DOI https://doi.org/10.7927/zc4h-hh18, licencia CC BY 4.0).

El detalle de la fuente, el diccionario de variables y las reglas de limpieza están en [`datos.md`](datos.md).

## Cómo reproducir

Requisitos: Python 3 y Google Chrome (lo usa kaleido para exportar los gráficos a PNG).

```
pip install -r requirements.txt
python analysis/01_obtener.py
python analysis/02_limpiar.py
python analysis/03_analizar.py
python analysis/04_visualizar.py
python analysis/05_pagina.py
```

| Script | Qué hace |
| --- | --- |
| `01_obtener.py` | Verifica el CSV original en `data/raw/` (hash SHA-256) y muestra su perfil. Los datos no se pueden descargar por script porque piden iniciar sesión en NASA Earthdata. |
| `02_limpiar.py` | Convierte `-9999` en faltante, conserva `N/A` como "Sin nombre" y corrige errores de redondeo. No elimina filas. Genera `data/clean/ciudades.csv`. |
| `03_analizar.py` | Calcula P1 a P4 y un análisis de sensibilidad, y guarda las tablas en `outputs/`. |
| `04_visualizar.py` | Genera un gráfico Plotly por pregunta (HTML y PNG) en `outputs/`. |
| `05_pagina.py` | Construye la página estática `docs/index.html` con los 4 gráficos. |

Para ver la página en tu computadora, sírvela desde la carpeta `docs/` y abre http://localhost:8000:

```
python -m http.server 8000 --directory docs
```

## Estructura de carpetas

```
data/raw/          CSV original, sin cambios
data/clean/        datos limpios generados por el código
data/documentacion/ documentación oficial del dataset (PDF)
analysis/          scripts 01 a 05
outputs/           tablas (CSV) y gráficos (HTML y PNG) generados
docs/              página publicada (index.html y assets/plotly.min.js)
especificacion.md  pregunta, alcance, preguntas de análisis y criterios de aceptación
datos.md           fuente, licencia, diccionario de variables y reglas de limpieza
memory.md          estado, decisiones, comprobaciones y registro del uso de IA
AGENTS.md          instrucciones para agentes de código (CLAUDE.md apunta a este archivo)
requirements.txt   dependencias de Python
```

## Herramientas usadas

- **Python** con **pandas** (limpieza y análisis), **Plotly** (gráficos interactivos) y **kaleido** (exportación a PNG).
- **Plotly.js** (licencia MIT): se copia desde el paquete de Plotly a `docs/assets/`, de modo que la página no carga nada desde fuera.
- **Claude Code** como asistente de programación, con la skill `inicia-tu-proyecto-datos`. Qué se le pidió, qué se aceptó o se cambió y cómo se comprobó está documentado en el registro de IA de [`memory.md`](memory.md).

## Limitaciones principales

- El indicador de disponibilidad incluye las calles.
- Según la documentación oficial, el espacio abierto público incluye también bosques, matorral, pastizales y huertos, y el área de las calles es una estimación hecha con el ancho mediano regional.
- Faltan datos de acceso en 4 262 de las 13 135 ciudades (32,4 %), sobre todo pequeñas.
- La identificación de espacios públicos depende de OpenStreetMap, cuya cobertura varía.
- El indicador no mide la calidad ni la seguridad de los espacios.

Las cifras de cada limitación están en la página y en `memory.md`.
