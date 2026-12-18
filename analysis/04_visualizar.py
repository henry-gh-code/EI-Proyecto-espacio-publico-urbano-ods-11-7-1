"""Etapa 4 - Visualizar.

Un gráfico Plotly por pregunta (P1-P4), guardado en outputs/ como HTML y PNG.
Todas las cifras se leen de data/clean/ciudades.csv y de los CSV de outputs/
generados por 03_analizar.py; no hay cifras escritas a mano.

Colores (paleta de referencia validada para daltonismo, slots 1 y 2):
  disponibilidad = azul  #257de0
  acceso         = naranja #f47230
"""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

RAIZ = Path(__file__).resolve().parent.parent
CLEAN = RAIZ / "data" / "clean" / "ciudades.csv"
OUT = RAIZ / "outputs"

AZUL = "#257de0"
NARANJA = "#f47230"
TINTA = "#191919"
TINTA_2 = "#666666"
GRILLA = "#e7e7e7"
EJE = "#c2c2c2"
FUENTE_TXT = ("Fuente: CIESIN (Columbia University). 2023. SDG Indicator 11.7.1: Urban Public Space, "
              "Availability and Access, 2023 Release. NASA SEDAC. https://doi.org/10.7927/eavc-4k45 · Licencia CC BY 4.0")
N_PAISES_DUMBBELL = 15
ANCHO, ALTO = 1200, 720


def num(x: float, dec: int = 0) -> str:
    """Formato español: espacio como separador de miles y coma decimal."""
    s = f"{x:,.{dec}f}"
    return s.replace(",", " ").replace(".", ",")


def estilo(fig: go.Figure, titulo: str, subtitulo: str, alto: int = ALTO) -> go.Figure:
    fig.update_layout(
        title=dict(text=f"<b>{titulo}</b><br><span style='font-size:14px;color:{TINTA_2}'>{subtitulo}</span>",
                   x=0.01, xanchor="left", y=0.97, yanchor="top", font=dict(size=21, color=TINTA)),
        font=dict(family="Segoe UI, system-ui, -apple-system, sans-serif", size=13, color=TINTA),
        paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        separators=", ",
        margin=dict(l=80, r=40, t=120, b=150),
        height=alto, width=ANCHO,
        hoverlabel=dict(bgcolor="#ffffff", bordercolor=EJE, font=dict(color=TINTA)),
        legend=dict(orientation="h", x=0.01, y=1.02, xanchor="left", yanchor="bottom",
                    font=dict(color=TINTA_2)),
    )
    fig.update_xaxes(showgrid=False, linecolor=EJE, ticks="outside", tickcolor=EJE,
                     tickfont=dict(color=TINTA_2), title_font=dict(color=TINTA_2))
    fig.update_yaxes(gridcolor=GRILLA, zeroline=False, linecolor=EJE,
                     tickfont=dict(color=TINTA_2), title_font=dict(color=TINTA_2))
    # Fuente anclada en píxeles bajo el área del gráfico, para que no se corte.
    fig.add_annotation(text=FUENTE_TXT, xref="paper", yref="paper", x=0, y=0, yshift=-105,
                       xanchor="left", yanchor="top", showarrow=False, name="fuente",
                       font=dict(size=11, color=TINTA_2))
    return fig


def guardar(fig: go.Figure, nombre: str) -> None:
    fig.write_html(OUT / f"{nombre}.html", include_plotlyjs="cdn", full_html=True)
    fig.write_image(OUT / f"{nombre}.png", width=fig.layout.width, height=fig.layout.height, scale=2)
    print(f"  -> outputs/{nombre}.html y outputs/{nombre}.png")


def p1(df: pd.DataFrame) -> None:
    """Histogramas de cada medida con la mediana marcada."""
    res = pd.read_csv(OUT / "p1_resumen_medidas.csv")
    filas = {}
    for medida, col in [("disponibilidad", "SDG1171pct"), ("acceso", "Pct_Access")]:
        filas[medida] = res[(res["medida"] == medida) & res["conjunto"].str.startswith("todas")].iloc[0]
    amb_disp = res[(res["medida"] == "disponibilidad") & (res["conjunto"] == "ciudades con ambas medidas")].iloc[0]

    nd, na = int(filas["disponibilidad"]["n_ciudades"]), int(filas["acceso"]["n_ciudades"])
    fig = make_subplots(rows=1, cols=2, horizontal_spacing=0.08, subplot_titles=(
        f"Disponibilidad: % del área urbana que es espacio público<br><sup>n = {num(nd)} ciudades</sup>",
        f"Acceso: % de población a menos de 400 m de un espacio abierto<br><sup>n = {num(na)} ciudades</sup>",
    ))
    for i, (medida, col, color) in enumerate([("disponibilidad", "SDG1171pct", AZUL),
                                              ("acceso", "Pct_Access", NARANJA)], start=1):
        datos = df[col].dropna()
        fig.add_trace(go.Histogram(
            x=datos, xbins=dict(start=0, end=100, size=2.5), marker=dict(color=color, line=dict(color="#ffffff", width=1)),
            name=medida.capitalize(), showlegend=False,
            hovertemplate="%{x} %<br>%{y} ciudades<extra></extra>"), row=1, col=i)
        med = filas[medida]["mediana"]
        fig.add_vline(x=med, line=dict(color=TINTA, width=2), row=1, col=i)
        fig.add_annotation(x=med, y=1, yref=f"y{'' if i == 1 else i} domain", xref=f"x{'' if i == 1 else i}",
                           text=f"Mediana: {num(med, 1)} %", showarrow=False, xanchor="left", xshift=6,
                           yanchor="top", font=dict(color=TINTA, size=13))
        fig.update_xaxes(title_text="Porcentaje (%)", range=[0, 100], dtick=10, row=1, col=i)
    fig.update_yaxes(title_text="Número de ciudades", row=1, col=1)
    estilo(fig, "P1 · ¿Cuánto espacio público tienen las ciudades del mundo?",
           f"La mediana de disponibilidad es {num(filas['disponibilidad']['mediana'], 1)} % del área urbana; "
           f"el acceso varía mucho entre ciudades. En las {num(int(amb_disp['n_ciudades']))} ciudades con ambas medidas, la mediana de disponibilidad sube a "
           f"{num(amb_disp['mediana'], 1)} %.")
    for a in fig.layout.annotations[:2]:
        a.font = dict(size=14, color=TINTA)
    guardar(fig, "p1_histogramas")


def p2() -> None:
    """Dispersión disponibilidad vs acceso, con cuadrantes por medianas."""
    c = pd.read_csv(OUT / "p2_ciudades.csv")
    corr = pd.read_csv(OUT / "p2_correlacion.csv").set_index("metodo")
    cuad = pd.read_csv(OUT / "p2_cuadrantes.csv").set_index("cuadrante")
    med_d = cuad["mediana_disponibilidad_corte"].iloc[0]
    med_a = cuad["mediana_acceso_corte"].iloc[0]
    rho = corr.loc["spearman", "coeficiente"]
    n = int(corr.loc["spearman", "n_ciudades"])

    c = c.sort_values("Total_POP", ascending=False)  # las grandes abajo, las pequeñas encima
    tam = np.clip(np.sqrt(c["Total_POP"]) / np.sqrt(c["Total_POP"].max()) * 40, 3, None)
    fig = go.Figure(go.Scattergl(
        x=c["SDG1171pct"], y=c["Pct_Access"], mode="markers",
        marker=dict(size=tam, color=AZUL, opacity=0.35, line=dict(color="#ffffff", width=0.5)),
        customdata=np.stack([c["UC_NM_MN"], c["CTR_MN_NM"], c["Total_POP"]], axis=-1),
        hovertemplate=("<b>%{customdata[0]}</b> (%{customdata[1]})<br>Población: %{customdata[2]:,.0f}<br>"
                       "Disponibilidad: %{x:.1f} %<br>Acceso: %{y:.1f} %<extra></extra>"),
        showlegend=False))
    fig.add_vline(x=med_d, line=dict(color=TINTA_2, width=1.5))
    fig.add_hline(y=med_a, line=dict(color=TINTA_2, width=1.5))
    fig.add_annotation(x=med_d, y=1.0, yref="paper", text=f"Mediana disponibilidad: {num(med_d, 1)} %",
                       showarrow=False, xanchor="left", xshift=6, yanchor="bottom", font=dict(color=TINTA_2, size=12))
    fig.add_annotation(x=100, y=med_a, text=f"Mediana acceso: {num(med_a, 1)} %",
                       showarrow=False, xanchor="right", yanchor="bottom", yshift=4, font=dict(color=TINTA_2, size=12))

    # Resumen de cuadrantes en un recuadro sobre la zona vacía (no tapa puntos).
    orden = [("ambas altas", "↗ arriba a la derecha"),
             ("disponibilidad baja, acceso alto", "↖ arriba a la izquierda"),
             ("disponibilidad alta, acceso bajo", "↘ abajo a la derecha"),
             ("ambas bajas", "↙ abajo a la izquierda")]
    lineas = ["<b>Ciudades por cuadrante</b> (cortes en las medianas)"]
    for nombre, pos in orden:
        fila = cuad.loc[nombre]
        lineas.append(f"{pos}: <b>{nombre.capitalize()}</b> · {num(fila['n_ciudades'])} ciudades "
                      f"({num(fila['pct_ciudades'], 1)} %)")
    fig.add_annotation(x=98, y=78, text="<br>".join(lineas), showarrow=False, xanchor="right", yanchor="top",
                       align="left", font=dict(color=TINTA, size=13), bgcolor="#ffffff",
                       bordercolor=EJE, borderwidth=1, borderpad=10)
    estilo(fig, "P2 · ¿Las dos medidas cuentan la misma historia en cada ciudad?",
           f"Relación positiva pero imperfecta: correlación de Spearman = {num(rho, 3)} · n = {num(n)} ciudades con ambas medidas. "
           f"Tamaño del punto = población.")
    fig.update_xaxes(title_text="Disponibilidad: % del área urbana que es espacio público",
                     range=[-1, 101], dtick=10)
    fig.update_yaxes(title_text="Acceso: % de población a menos de 400 m", range=[0, 101], dtick=10)
    guardar(fig, "p2_dispersion")


def p3() -> None:
    """Gráfico de pesas: los países que más cambian de puesto."""
    r = pd.read_csv(OUT / "p3_ranking_paises.csv")
    res = pd.read_csv(OUT / "p3_resumen.csv").set_index("indicador")["valor"]
    n_paises = int(res["paises_en_ranking"])
    n_ciudades = int(res["ciudades_en_ranking"])
    top = r.sort_values("cambio_absoluto", ascending=False).head(N_PAISES_DUMBBELL)
    top = top.sort_values("cambio_puestos")  # los que bajan arriba, los que suben abajo
    etiquetas = [f"{p}  (n = {n})" for p, n in zip(top["CTR_MN_NM"], top["n_ciudades_ambas"])]

    fig = go.Figure()
    for y, d, a in zip(etiquetas, top["puesto_disponibilidad"], top["puesto_acceso"]):
        fig.add_trace(go.Scatter(x=[d, a], y=[y, y], mode="lines", line=dict(color=EJE, width=2),
                                 hoverinfo="skip", showlegend=False))
    for nombre, col, pct, color in [("Puesto por disponibilidad", "puesto_disponibilidad", "disponibilidad_pct", AZUL),
                                    ("Puesto por acceso", "puesto_acceso", "acceso_pct", NARANJA)]:
        fig.add_trace(go.Scatter(
            x=top[col], y=etiquetas, mode="markers+text", name=nombre,
            marker=dict(size=13, color=color, line=dict(color="#ffffff", width=2)),
            text=top[col].astype(str), textposition="top center", textfont=dict(size=11, color=TINTA_2),
            customdata=top[pct], hovertemplate="%{y}<br>" + nombre + ": %{x}<br>Valor: %{customdata:.1f} %<extra></extra>"))
    estilo(fig, f"P3 · Los {N_PAISES_DUMBBELL} países que más cambian de puesto según la medida",
           f"Ranking de {num(n_paises)} países con al menos 10 ciudades con ambas medidas ({num(n_ciudades)} ciudades). "
           f"Mediana del cambio: {num(res['mediana_cambio_absoluto_puestos'])} puestos · "
           f"Spearman entre países = {num(res['spearman_puestos'], 3)}.<br>"
           f"Ordenados de arriba abajo desde el país que más mejora hasta el que más cae en puesto "
           f"al pasar de disponibilidad a acceso.", alto=800)
    fig.update_layout(margin=dict(t=145))
    fig.update_xaxes(title_text=f"Puesto en el ranking (1 = más espacio público; {n_paises} = menos)",
                     range=[n_paises + 3, -2], dtick=10, showgrid=True, gridcolor=GRILLA)
    fig.update_yaxes(title_text="", showgrid=False, tickfont=dict(color=TINTA))
    fig.update_layout(margin=dict(l=300))
    fig.update_annotations(selector=dict(name="fuente"), x=0, xref="paper", xshift=-280)
    guardar(fig, "p3_ranking_paises")


def p4() -> None:
    """Barras agrupadas: mediana de cada medida por tamaño de ciudad."""
    t = pd.read_csv(OUT / "p4_tamano_ciudad.csv")
    cob = pd.read_csv(OUT / "p4_cobertura_acceso.csv")
    n_total = int(t["n_ciudades"].sum())
    x = [f"{g}<br><sup>n = {num(n)} ciudades</sup>" for g, n in zip(t["grupo_tamano"], t["n_ciudades"])]
    fig = go.Figure()
    for nombre, col, color in [("Mediana de disponibilidad (% del área)", "mediana_disponibilidad", AZUL),
                               ("Mediana de acceso (% de la población)", "mediana_acceso", NARANJA)]:
        fig.add_trace(go.Bar(
            x=x, y=t[col], name=nombre, marker=dict(color=color, cornerradius=4),
            text=[f"{num(v, 1)} %" for v in t[col]], textposition="outside",
            textfont=dict(color=TINTA, size=13),
            hovertemplate="%{x}<br>" + nombre + ": %{y:.1f} %<extra></extra>"))
    peq = cob.iloc[0]
    estilo(fig, "P4 · Las ciudades más grandes tienden a tener más espacio público y mejor acceso",
           f"Medianas por tamaño de población · n = {num(n_total)} ciudades con ambas medidas. "
           f"Ojo: solo el {num(peq['pct_con_acceso'], 1)} % de las ciudades de {peq['grupo_tamano']} tiene dato de acceso.")
    fig.update_layout(barmode="group", bargap=0.3, bargroupgap=0.06)
    fig.update_xaxes(title_text="Tamaño de la ciudad (habitantes)")
    fig.update_yaxes(title_text="Mediana (%)", range=[0, max(t["mediana_acceso"]) * 1.15], dtick=10)
    guardar(fig, "p4_tamano_ciudad")


def main() -> None:
    df = pd.read_csv(CLEAN)
    p1(df)
    p2()
    p3()
    p4()


if __name__ == "__main__":
    main()
