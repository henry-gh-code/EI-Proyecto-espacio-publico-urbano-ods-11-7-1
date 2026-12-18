"""Etapa 5 - Publicar (construcción de la página).

Genera docs/index.html, una página estática con los 4 gráficos interactivos de
outputs/ (P1-P4). Todas las cifras del texto se leen de data/clean/ciudades.csv
y de los CSV de outputs/; no hay cifras escritas a mano.

Sin recursos externos: Plotly.js se copia desde el paquete plotly instalado
(plotly/package_data/plotly.min.js) a docs/assets/, y la página usa la fuente
del sistema.
"""

import html
import importlib.util
import re
import shutil
from pathlib import Path

import pandas as pd
import plotly

RAIZ = Path(__file__).resolve().parent.parent
CLEAN = RAIZ / "data" / "clean" / "ciudades.csv"
OUT = RAIZ / "outputs"
DOCS = RAIZ / "docs"
ASSETS = DOCS / "assets"

DOI = "https://doi.org/10.7927/eavc-4k45"
LICENCIA_URL = "https://creativecommons.org/licenses/by/4.0/deed.es"
FECHA_ACCESO = "17 de diciembre de 2026"
DOI_DOC = "https://doi.org/10.7927/zc4h-hh18"
# Cita sugerida en la p. 1 del PDF de documentación.
CITA_DOC = ("CIESIN (Columbia University). 2023. <i>Documentation for the Sustainable Development Goal "
            "Indicators (SDGI) Data Sets, 2023 Release</i>. Palisades, NY: NASA Socioeconomic Data and "
            f"Applications Center (SEDAC). <a href=\"{DOI_DOC}\">{DOI_DOC}</a>. Accedido el {FECHA_ACCESO}.")
MAX_CIUDADES_INESTABLE = 13  # P3: países que entran con 10 a 13 ciudades (pedido de la persona usuaria)
CITA = ("CIESIN (Columbia University). 2023. <i>SDG Indicator 11.7.1: Urban Public Space, "
        "Availability and Access, 2023 Release</i>. Palisades, NY: NASA Socioeconomic Data and "
        f"Applications Center (SEDAC). <a href=\"{DOI}\">{DOI}</a>. Accedido el {FECHA_ACCESO}.")


def cargar_modulo(nombre: str):
    """Importa un script de analysis/ (sus nombres empiezan con número)."""
    spec = importlib.util.spec_from_file_location(nombre, RAIZ / "analysis" / f"{nombre}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


analizar = cargar_modulo("03_analizar")
visualizar = cargar_modulo("04_visualizar")
num = visualizar.num  # mismo formato numérico que los gráficos
esc = html.escape


def pct(x: float, dec: int = 1) -> str:
    return f"{num(x, dec)}&nbsp;%"


def grafico(nombre: str) -> str:
    """Extrae el gráfico de outputs/<nombre>.html sin el script remoto de Plotly."""
    texto = (OUT / f"{nombre}.html").read_text(encoding="utf-8")
    cuerpo = re.search(r"<body>(.*)</body>", texto, flags=re.S).group(1)
    cuerpo = re.sub(r'<script[^>]*src="https://cdn\.plot\.ly/[^"]*"[^>]*>\s*</script>', "", cuerpo)
    assert "cdn.plot.ly" not in cuerpo, f"{nombre}: quedó una referencia remota a Plotly"
    return cuerpo.strip()


def tabla(df: pd.DataFrame, encabezados: list[str], resumen: str) -> str:
    filas = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in fila) + "</tr>" for fila in df.itertuples(index=False))
    cab = "".join(f"<th scope=\"col\">{esc(h)}</th>" for h in encabezados)
    return (f"<details class=\"tabla\"><summary>{esc(resumen)}</summary><div class=\"tabla-scroll\">"
            f"<table><thead><tr>{cab}</tr></thead><tbody>{filas}</tbody></table></div></details>")


def seccion(id_: str, etiqueta: str, pregunta: str, nombre_grafico: str, texto: str, tabla_html: str) -> str:
    return f"""
  <section id="{id_}" class="pregunta">
    <p class="etiqueta">{etiqueta}</p>
    <h2>{esc(pregunta)}</h2>
    <div class="interpretacion">{texto}</div>
    <p class="aviso-movil">Desliza horizontalmente para ver el gráfico completo.</p>
    <div class="grafico" role="figure" aria-label="{esc(pregunta)}">
      {grafico(nombre_grafico)}
    </div>
    {tabla_html}
  </section>"""


def main() -> None:
    DOCS.mkdir(exist_ok=True)
    ASSETS.mkdir(exist_ok=True)
    origen_js = Path(plotly.__file__).parent / "package_data" / "plotly.min.js"
    shutil.copy2(origen_js, ASSETS / "plotly.min.js")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")

    # --- Datos base ---
    df = pd.read_csv(CLEAN)
    n_total = len(df)
    n_paises_total = df["CTR_MN_ISO"].nunique()
    n_sin_acceso = int((~df["tiene_acceso"]).sum())
    n_ambas = int(df["tiene_ambas"].sum())

    # --- P1 ---
    p1 = pd.read_csv(OUT / "p1_resumen_medidas.csv")
    d_all = p1[(p1["medida"] == "disponibilidad") & p1["conjunto"].str.startswith("todas")].iloc[0]
    a_all = p1[(p1["medida"] == "acceso") & p1["conjunto"].str.startswith("todas")].iloc[0]
    d_amb = p1[(p1["medida"] == "disponibilidad") & (p1["conjunto"] == "ciudades con ambas medidas")].iloc[0]
    texto_p1 = (
        f"<p>En las {num(d_all['n_ciudades'])} ciudades con dato de disponibilidad, la mediana es "
        f"{pct(d_all['mediana'])} del área urbana; la mitad central de las ciudades está entre "
        f"{pct(d_all['q1'])} y {pct(d_all['q3'])}. En las {num(a_all['n_ciudades'])} ciudades con dato de acceso, "
        f"la mediana es {pct(a_all['mediana'])} de la población, y la mitad central está entre "
        f"{pct(a_all['q1'])} y {pct(a_all['q3'])}.</p>"
        f"<p>Si se toman solo las {num(d_amb['n_ciudades'])} ciudades que tienen las dos medidas, la mediana de "
        f"disponibilidad es {pct(d_amb['mediana'])}: las ciudades sin dato de acceso tienden a tener valores de "
        f"disponibilidad más bajos.</p>")
    t1 = p1.copy()
    t1_html = tabla(pd.DataFrame({
        "m": t1["medida"].str.capitalize(), "c": t1["conjunto"], "n": t1["n_ciudades"].map(num),
        "q1": t1["q1"].map(lambda v: pct(v)), "med": t1["mediana"].map(lambda v: pct(v)),
        "q3": t1["q3"].map(lambda v: pct(v))}),
        ["Medida", "Conjunto", "Ciudades", "Q1", "Mediana", "Q3"], "Ver los datos del gráfico en tabla")

    # --- P2 ---
    corr = pd.read_csv(OUT / "p2_correlacion.csv").set_index("metodo")
    cruce = pd.read_csv(OUT / "p2_cruce_cuartiles.csv").set_index("disponibilidad_cuartil")
    cuad = pd.read_csv(OUT / "p2_cuadrantes.csv").set_index("cuadrante")
    disc = pd.read_csv(OUT / "p2_ciudades_discordantes.csv")
    n_p2 = int(corr.loc["spearman", "n_ciudades"])
    mismo_cuartil = sum(int(cruce.loc[f"Q{i}", f"acceso_Q{i}"]) for i in range(1, 5))
    cruzados = cuad.loc[["disponibilidad alta, acceso bajo", "disponibilidad baja, acceso alto"]]
    n_disc_ab = int((disc["discordancia"] == "disponibilidad alta, acceso bajo").sum())
    n_disc_ba = int((disc["discordancia"] == "disponibilidad baja, acceso alto").sum())
    texto_p2 = (
        f"<p>En las {num(n_p2)} ciudades con ambas medidas, la correlación de Spearman entre disponibilidad y acceso "
        f"es {num(corr.loc['spearman', 'coeficiente'], 3)}: las dos medidas tienden a moverse juntas, pero no ordenan "
        f"igual a las ciudades.</p>"
        f"<p>{num(mismo_cuartil)} ciudades ({pct(mismo_cuartil / n_p2 * 100)}) quedan en el mismo cuartil con ambas "
        f"medidas. {num(cruzados['n_ciudades'].sum())} ciudades ({pct(cruzados['pct_ciudades'].sum())}) quedan por "
        f"encima de la mediana en una medida y por debajo en la otra. En los extremos, {num(n_disc_ab)} ciudades están "
        f"en el cuartil superior de disponibilidad y en el inferior de acceso, y {num(n_disc_ba)} en la situación "
        f"inversa (lista completa en <code>outputs/p2_ciudades_discordantes.csv</code>).</p>")
    orden_c = ["ambas altas", "disponibilidad baja, acceso alto", "disponibilidad alta, acceso bajo", "ambas bajas"]
    t2 = cuad.loc[orden_c].reset_index()
    t2_html = tabla(pd.DataFrame({
        "c": t2["cuadrante"].str.capitalize(), "n": t2["n_ciudades"].map(num),
        "p": t2["pct_ciudades"].map(lambda v: pct(v))}),
        ["Cuadrante (cortes en las medianas)", "Ciudades", "% de ciudades"], "Ver los datos del gráfico en tabla")

    # --- P3 ---
    r = pd.read_csv(OUT / "p3_ranking_paises.csv")
    res3 = pd.read_csv(OUT / "p3_resumen.csv").set_index("indicador")["valor"]
    n_top = visualizar.N_PAISES_DUMBBELL
    sube = r.loc[r["cambio_puestos"].idxmax()]
    baja = r.loc[r["cambio_puestos"].idxmin()]
    ambas_por_pais = df.groupby("CTR_MN_ISO")["tiene_ambas"].sum()
    n_fuera_total = int((ambas_por_pais < analizar.MIN_CIUDADES_PAIS).sum())
    n_fuera_pocas = int(((ambas_por_pais > 0) & (ambas_por_pais < analizar.MIN_CIUDADES_PAIS)).sum())
    n_fuera_cero = int((ambas_por_pais == 0).sum())
    assert n_fuera_total == n_fuera_pocas + n_fuera_cero == n_paises_total - int(res3["paises_en_ranking"])
    inestables = r[r["n_ciudades_ambas"].between(analizar.MIN_CIUDADES_PAIS, MAX_CIUDADES_INESTABLE)]
    texto_p3 = (
        f"<p>Entran al ranking {num(res3['paises_en_ranking'])} de los {num(n_paises_total)} países del dataset: los "
        f"que tienen al menos {analizar.MIN_CIUDADES_PAIS} ciudades con ambas medidas "
        f"({num(res3['ciudades_en_ranking'])} ciudades). No entran {num(n_fuera_total)} países: {num(n_fuera_pocas)} "
        f"por tener menos de {analizar.MIN_CIUDADES_PAIS} ciudades con ambas medidas y {num(n_fuera_cero)} por no "
        f"tener ninguna. Cada país se calcula con las mismas ciudades en las dos medidas, sumando áreas y "
        f"poblaciones.</p>"
        f"<p>{num(len(inestables))} países entran con solo {analizar.MIN_CIUDADES_PAIS} a {MAX_CIUDADES_INESTABLE} "
        f"ciudades; con tan pocas ciudades, su puesto es más inestable.</p>"
        f"<p>La correlación de Spearman entre los valores de los países es {num(res3['spearman_puestos'], 3)} y, en "
        f"mediana, un país cambia {num(res3['mediana_cambio_absoluto_puestos'])} puestos al pasar de una medida a "
        f"la otra. El mayor ascenso es el de {esc(sube['CTR_MN_NM'])} (del puesto {sube['puesto_disponibilidad']} "
        f"al {sube['puesto_acceso']}) y el mayor descenso, el de {esc(baja['CTR_MN_NM'])} (del puesto "
        f"{baja['puesto_disponibilidad']} al {baja['puesto_acceso']}). El gráfico muestra los {n_top} países que más "
        f"cambian.</p>")
    t3 = r.sort_values("cambio_absoluto", ascending=False).head(n_top).sort_values("cambio_puestos", ascending=False)
    t3_html = tabla(pd.DataFrame({
        "p": t3["CTR_MN_NM"].map(esc), "n": t3["n_ciudades_ambas"].map(num),
        "d": t3["disponibilidad_pct"].map(lambda v: pct(v)), "pd": t3["puesto_disponibilidad"],
        "a": t3["acceso_pct"].map(lambda v: pct(v)), "pa": t3["puesto_acceso"],
        "c": t3["cambio_puestos"].map(lambda v: f"{v:+d}")}),
        ["País", "Ciudades", "Disponibilidad", "Puesto", "Acceso", "Puesto", "Cambio"],
        f"Ver los datos de los {n_top} países en tabla")

    # --- P4 ---
    t4 = pd.read_csv(OUT / "p4_tamano_ciudad.csv")
    cob = pd.read_csv(OUT / "p4_cobertura_acceso.csv")
    peq, gra = t4.iloc[0], t4.iloc[-1]
    # El texto afirma que las medianas aumentan con el tamaño: comprobarlo con los datos.
    assert t4["mediana_disponibilidad"].is_monotonic_increasing and t4["mediana_acceso"].is_monotonic_increasing, \
        "Las medianas de P4 ya no crecen con el tamaño: revisar el texto de la página"
    assert d_amb["mediana"] > d_all["mediana"], "Revisar el texto de P1 sobre las ciudades sin dato de acceso"
    texto_p4 = (
        f"<p>En las {num(t4['n_ciudades'].sum())} ciudades con ambas medidas, las medianas aumentan con el tamaño de "
        f"la ciudad. En el grupo de {esc(peq['grupo_tamano'])} habitantes, la mediana de disponibilidad es "
        f"{pct(peq['mediana_disponibilidad'])} y la de acceso {pct(peq['mediana_acceso'])}. En el grupo de "
        f"{esc(gra['grupo_tamano'])}, son {pct(gra['mediana_disponibilidad'])} y {pct(gra['mediana_acceso'])}.</p>"
        f"<p>La cobertura del dato de acceso no es pareja: tienen ese dato el {pct(cob.iloc[0]['pct_con_acceso'])} de "
        f"las ciudades de {esc(cob.iloc[0]['grupo_tamano'])} habitantes y el {pct(cob.iloc[-1]['pct_con_acceso'])} de "
        f"las de {esc(cob.iloc[-1]['grupo_tamano'])}.</p>")
    t4m = t4.merge(cob[["grupo_tamano", "pct_con_acceso"]], on="grupo_tamano")
    t4_html = tabla(pd.DataFrame({
        "g": t4m["grupo_tamano"].map(esc), "n": t4m["n_ciudades"].map(num),
        "d": t4m["mediana_disponibilidad"].map(lambda v: pct(v)), "a": t4m["mediana_acceso"].map(lambda v: pct(v)),
        "c": t4m["pct_con_acceso"].map(lambda v: pct(v))}),
        ["Tamaño (habitantes)", "Ciudades", "Mediana disponibilidad", "Mediana acceso", "Ciudades del grupo con dato de acceso"],
        "Ver los datos del gráfico en tabla")

    # --- Limitaciones (cifras desde los CSV) ---
    limitaciones = f"""
    <ul>
      <li><strong>El indicador incluye las calles.</strong> La disponibilidad suma espacio abierto público y calles;
        no equivale solo a parques o plazas (documentación, p.&nbsp;9 y p.&nbsp;18).</li>
      <li><strong>El espacio abierto público es amplio.</strong> Además de parques, jardines, juegos infantiles y canchas,
        incluye bosques, reservas naturales, matorral, pastizales y huertos. Las calles incluyen veredas y calles
        peatonales (documentación, tabla&nbsp;4, p.&nbsp;11).</li>
      <li><strong>El área de las calles es una estimación.</strong> OpenStreetMap registra las calles como líneas;
        su área se estimó con el ancho mediano de las calles de cada región del mundo (documentación, p.&nbsp;9 y
        figura&nbsp;1, p.&nbsp;10).</li>
      <li><strong>Faltan datos de acceso en {num(n_sin_acceso)} de {num(n_total)} ciudades</strong>, sobre todo
        pequeñas: en el grupo de {esc(cob.iloc[0]['grupo_tamano'])} habitantes solo el
        {pct(cob.iloc[0]['pct_con_acceso'])} tiene el dato. En el archivo ese dato figura con el código
        <code>-9999</code>, que según la documentación significa que el indicador no se pudo calcular por falta de
        datos de entrada o por un numerador inexacto (documentación, p.&nbsp;12). No indica que en esas ciudades
        falte espacio público. Las comparaciones entre medidas usan solo las {num(n_ambas)} ciudades que tienen
        ambas.</li>
      <li><strong>OpenStreetMap es incompleto.</strong> La documentación advierte que la digitalización mundial de
        OpenStreetMap es incompleta y que la calidad y la completitud de sus clasificaciones y etiquetas pueden
        variar entre países y dentro de cada país (documentación, p.&nbsp;19).</li>
      <li><strong>No mide calidad ni seguridad.</strong> El indicador cuenta superficie y distancia; no dice si un
        espacio está cuidado, es seguro, accesible para todas las personas o se usa.</li>
      <li><strong>Nombres de países en inglés</strong>, tal como vienen en el dataset.</li>
      <li><strong>P3 muestra solo los {n_top} países que más cambian de puesto.</strong> El ranking completo de
        {num(res3['paises_en_ranking'])} países está en <code>outputs/p3_ranking_paises.csv</code>.</li>
    </ul>"""

    pagina = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Espacio público urbano en el mundo: disponibilidad y acceso (ODS 11.7.1)</title>
<meta name="description" content="Cuánto espacio público tienen las ciudades del mundo y si la imagen cambia según se mida por disponibilidad o por acceso a menos de 400 m.">
<style>
  :root {{
    --superficie: #ffffff; --plano: #f9f9f9; --tinta: #191919; --tinta-2: #666666;
    --linea: #e7e7e7; --borde: #c2c2c2;
    --disponibilidad: #257de0; --acceso: #f47230;
    --ancho-texto: 46rem;
  }}
  * {{ box-sizing: border-box; }}
  html {{ -webkit-text-size-adjust: 100%; }}
  body {{ margin: 0; background: var(--plano); color: var(--tinta);
         font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; line-height: 1.6; font-size: 1.0625rem; }}
  main {{ max-width: 1280px; margin: 0 auto; padding: 0 1rem 3rem; }}
  header.portada {{ background: var(--superficie); border-bottom: 1px solid var(--linea); }}
  header.portada .interior {{ max-width: 1280px; margin: 0 auto; padding: 2.5rem 1rem 2rem; }}
  h1 {{ font-size: clamp(1.6rem, 4vw, 2.4rem); line-height: 1.2; margin: 0 0 .75rem; max-width: 52rem; }}
  h2 {{ font-size: clamp(1.25rem, 3vw, 1.6rem); line-height: 1.3; margin: .25rem 0 .75rem; }}
  p, ul {{ max-width: var(--ancho-texto); }}
  .pregunta-principal {{ font-size: 1.15rem; color: var(--tinta); }}
  .leyenda {{ display: flex; flex-wrap: wrap; gap: .5rem 1.5rem; margin: 1rem 0 0; padding: 0; list-style: none; color: var(--tinta-2); }}
  .leyenda li {{ display: flex; align-items: center; gap: .5rem; }}
  .marca {{ width: .9rem; height: .9rem; border-radius: 3px; display: inline-block; flex: none; }}
  .marca.disp {{ background: var(--disponibilidad); }} .marca.acc {{ background: var(--acceso); }}
  nav.indice {{ margin: 1.5rem 0 0; font-size: .95rem; }}
  nav.indice a {{ color: var(--tinta); margin-right: 1rem; white-space: nowrap; }}
  section {{ background: var(--superficie); border: 1px solid var(--linea); border-radius: 8px;
            padding: 1.5rem 1.25rem; margin: 1.5rem 0; }}
  .etiqueta {{ margin: 0; font-size: .85rem; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; color: var(--tinta-2); }}
  .cifras {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(10rem, 1fr)); gap: 1rem; max-width: var(--ancho-texto); margin: 1rem 0 0; }}
  .cifra {{ border-left: 3px solid var(--borde); padding-left: .75rem; }}
  .cifra strong {{ display: block; font-size: 1.5rem; line-height: 1.2; }}
  .cifra span {{ color: var(--tinta-2); font-size: .95rem; }}
  .grafico {{ overflow-x: auto; -webkit-overflow-scrolling: touch; margin: 1rem -1.25rem 0; padding: 0 1.25rem;
             border-top: 1px solid var(--linea); border-bottom: 1px solid var(--linea); }}
  .grafico > div {{ min-width: 1200px; }}
  .aviso-movil {{ display: none; font-size: .9rem; color: var(--tinta-2); margin: .5rem 0 0; }}
  details.tabla {{ margin-top: 1rem; }}
  details.tabla summary {{ cursor: pointer; color: var(--tinta); font-weight: 600; }}
  .tabla-scroll {{ overflow-x: auto; }}
  table {{ border-collapse: collapse; margin-top: .75rem; font-size: .95rem; font-variant-numeric: tabular-nums; }}
  th, td {{ text-align: left; padding: .4rem .75rem .4rem 0; border-bottom: 1px solid var(--linea); vertical-align: top; }}
  th {{ color: var(--tinta-2); font-weight: 600; }}
  code {{ font-size: .9em; background: var(--plano); padding: .05rem .3rem; border-radius: 4px; overflow-wrap: anywhere; }}
  a {{ color: #1757ac; }}
  footer {{ max-width: 1280px; margin: 0 auto; padding: 1rem 1rem 3rem; color: var(--tinta-2); font-size: .9rem; }}
  @media (max-width: 1240px) {{ .aviso-movil {{ display: block; }} }}
  @media (max-width: 600px) {{
    body {{ font-size: 1rem; }}
    section {{ padding: 1.25rem 1rem; border-radius: 0; margin: 1rem -1rem; border-left: 0; border-right: 0; }}
    .grafico {{ margin: 1rem -1rem 0; padding: 0 1rem; }}
  }}
</style>
<script src="assets/plotly.min.js"></script>
</head>
<body>
<header class="portada">
  <div class="interior">
    <p class="etiqueta">Indicador ODS 11.7.1 · Edición 2023</p>
    <h1>Espacio público urbano en el mundo: ¿cambia la imagen según cómo se mida?</h1>
    <p class="pregunta-principal"><strong>Pregunta principal:</strong> ¿cuánto espacio público (calles y espacios
      abiertos) tienen las ciudades del mundo, y cambia esa imagen si se mide por <strong>disponibilidad</strong>
      (porcentaje del área urbana que es espacio público) o por <strong>acceso</strong> (porcentaje de la población
      que vive a menos de 400&nbsp;m de un espacio público abierto)?</p>
    <ul class="leyenda" aria-label="Colores de las medidas">
      <li><span class="marca disp" aria-hidden="true"></span>Disponibilidad: % del área urbana</li>
      <li><span class="marca acc" aria-hidden="true"></span>Acceso: % de la población a menos de 400&nbsp;m</li>
    </ul>
    <div class="cifras">
      <div class="cifra"><strong>{num(n_total)}</strong><span>ciudades (centros urbanos)</span></div>
      <div class="cifra"><strong>{num(n_paises_total)}</strong><span>países</span></div>
      <div class="cifra"><strong>{num(n_ambas)}</strong><span>ciudades con ambas medidas</span></div>
    </div>
    <nav class="indice" aria-label="Secciones">
      <a href="#para-quien">Para quién</a><a href="#p1">P1</a><a href="#p2">P2</a><a href="#p3">P3</a><a href="#p4">P4</a>
      <a href="#limitaciones">Limitaciones</a><a href="#etica">Ética</a><a href="#fuente">Fuente</a>
    </nav>
  </div>
</header>
<main>
  <section id="para-quien">
    <p class="etiqueta">Contexto</p>
    <h2>Para quién es y qué decisión apoya</h2>
    <p>Está pensado para personas que planifican y gestionan ciudades. Ayuda a decidir qué medida mirar (o si
      conviene mirar las dos) antes de evaluar a una ciudad o a un país y priorizar inversión en espacio público,
      porque la posición de una ciudad o de un país puede cambiar según la medida que se use.</p>
  </section>
{seccion("p1", "P1", "¿Cuánto espacio público tienen las ciudades del mundo?", "p1_histogramas", texto_p1, t1_html)}
{seccion("p2", "P2", "¿Las dos medidas cuentan la misma historia en cada ciudad?", "p2_dispersion", texto_p2, t2_html)}
{seccion("p3", "P3", "¿Cambia el ranking de países según la medida?", "p3_ranking_paises", texto_p3, t3_html)}
{seccion("p4", "P4", "¿Depende la imagen del tamaño de la ciudad?", "p4_tamano_ciudad", texto_p4, t4_html)}
  <section id="limitaciones">
    <p class="etiqueta">Antes de sacar conclusiones</p>
    <h2>Limitaciones</h2>
    {limitaciones}
  </section>
  <section id="etica">
    <p class="etiqueta">Uso responsable</p>
    <h2>Consideración ética</h2>
    <p>Los datos son agregados por centro urbano y no contienen información de personas. Aun así, los rankings
      pueden leerse como juicios sobre ciudades o países: una posición baja puede deberse a la medida elegida, a
      datos faltantes o a la cobertura de OpenStreetMap, y no necesariamente a la gestión local. Estos resultados sirven para
      orientar preguntas, no para sancionar ni comparar sin contexto. Cualquier decisión sobre espacio público
      debería considerar la calidad, la seguridad y el uso real de los espacios, y la participación de quienes
      viven en cada ciudad.</p>
  </section>
  <section id="fuente">
    <p class="etiqueta">Datos</p>
    <h2>Fuente y licencia</h2>
    <p>{CITA}</p>
    <p>Según su documentación oficial, el dataset se construyó con estos insumos:</p>
    <ul>
      <li><strong>OpenStreetMap</strong>: calles y espacios públicos, datos descargados el 31 de marzo de 2022
        (p.&nbsp;5 y tabla&nbsp;1, p.&nbsp;6).</li>
      <li><strong>WorldPop</strong>: población de 2020 (<i>Unconstrained Individual Countries 2020 UN Adjusted</i>,
        resolución de 100&nbsp;m) (p.&nbsp;4–6).</li>
      <li><strong>GHS-UCDB R2019A</strong>: límites de los centros urbanos, con referencia a 2015 (p.&nbsp;4,
        tabla&nbsp;1, p.&nbsp;6, y p.&nbsp;17).</li>
    </ul>
    <p>Documentación: {CITA_DOC}</p>
    <p>Datos publicados bajo licencia <a href="{LICENCIA_URL}">Creative Commons Atribución 4.0 Internacional
      (CC BY 4.0)</a>. Los cálculos y gráficos de esta página son una elaboración propia a partir de esos datos.</p>
  </section>
</main>
<footer>
  <p>Página generada con Python (pandas y Plotly) por <code>analysis/05_pagina.py</code>. Todas las cifras se leen de
    <code>data/clean/ciudades.csv</code> y de los archivos de <code>outputs/</code>. Gráficos interactivos con
    Plotly.js (licencia MIT), incluido en la propia página.</p>
</footer>
</body>
</html>
"""
    (DOCS / "index.html").write_text(pagina, encoding="utf-8")
    tam = (DOCS / "index.html").stat().st_size / 1e6
    print(f"docs/index.html generado ({tam:.1f} MB) y docs/assets/plotly.min.js copiado.")
    externos = re.findall(r'(?:src|href)="(https?://[^"]+)"', pagina)
    print("Recursos cargados desde fuera (src):", [u for u in re.findall(r'src="(https?://[^"]+)"', pagina)] or "ninguno")
    print("Enlaces externos (href):", sorted(set(u for u in externos if u.startswith("http"))))


if __name__ == "__main__":
    main()
