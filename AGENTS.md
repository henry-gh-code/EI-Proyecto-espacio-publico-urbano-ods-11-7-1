# Instrucciones para el agente

Proyecto: espacio público urbano en el mundo (ODS 11.7.1), comparando disponibilidad (`SDG1171pct`) y acceso a menos de 400 m (`Pct_Access`), por ciudad y por país.

## Antes de trabajar

Lee `especificacion.md`, `datos.md` y `memory.md`. Responde en español.

## Tecnología

- Python 3.15 con pandas 3.x y Plotly. Dependencias en `requirements.txt`.
- Scripts `.py` en `analysis/`, numerados por etapa: `01_obtener.py`, `02_limpiar.py`, `03_analizar.py`, `04_visualizar.py`.
- Página estática en `docs/index.html`.

## Estructura

```
data/raw/      CSV original, sin cambios
data/clean/    datos limpios generados por el código
analysis/      scripts de obtención, limpieza, análisis y gráficos
outputs/       tablas (CSV) y gráficos (HTML/PNG) generados
docs/          página publicada; solo usa lo que hay en outputs/
README.md      pregunta, fuente, cómo ejecutar y enlace al despliegue
requirements.txt
```

## Reglas

- No inventes datos ni cifras. Toda cifra de la página o del README sale de un archivo en `outputs/` generado por los scripts.
- Haz todo cálculo en Python. La página no calcula nada por su cuenta.
- No modifiques `data/raw/`.
- Sigue las reglas de limpieza de `datos.md`, en especial: `-9999` → faltante, `N/A` en `UC_NM_MN` = "Sin nombre" (no nulo), clave = `OID_`, no eliminar filas.
- Agrega los países con sumas de áreas y poblaciones, nunca promediando porcentajes.
- Al comparar las dos medidas, usa las mismas ciudades y reporta cuántas son.
- Cada gráfico lleva título, ejes con unidad y la cita de la fuente de `datos.md`.
- Usa solo la fuente CIESIN / NASA SEDAC 2023, sin regiones ni otras fuentes. Si algo requiere cambiar el alcance, propón un plan y espera aprobación.
- **Dependencias**: si necesitas una herramienta, librería o programa que no está en `requirements.txt` (por ejemplo SciPy o kaleido), **no tomes un camino alternativo por tu cuenta** y no lo instales. Detente, di qué necesitas, para qué y qué alternativa habría, y espera la respuesta de la persona usuaria. Si lo aprueba, agrégalo a `requirements.txt`.
- Avanza una etapa por vez. Al terminar cada una, ejecuta sus comprobaciones de `especificacion.md` y anota en `memory.md` los resultados reales y el registro de IA.
