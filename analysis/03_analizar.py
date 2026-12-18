"""Etapa 3 - Analizar.

Calcula las preguntas P1-P4 de especificacion.md a partir de
data/clean/ciudades.csv y guarda una o más tablas por pregunta en outputs/.

Medidas:
  disponibilidad = SDG1171pct  (% del centro urbano que es espacio público)
  acceso         = Pct_Access  (% de población a menos de 400 m de un espacio abierto)

Fuente: CIESIN (Columbia University). 2023. SDG Indicator 11.7.1: Urban Public
Space, Availability and Access, 2023 Release. Palisades, NY: NASA SEDAC.
https://doi.org/10.7927/eavc-4k45. Accedido el 17 de diciembre de 2026.
"""

from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
CLEAN = RAIZ / "data" / "clean" / "ciudades.csv"
OUT = RAIZ / "outputs"

MEDIDAS = {"disponibilidad": "SDG1171pct", "acceso": "Pct_Access"}
MIN_CIUDADES_PAIS = 10  # decisión de la persona usuaria (2026-12-18)
CORTES_TAMANO = [0, 50_000, 300_000, 1_000_000, np.inf]
ETIQUETAS_TAMANO = ["< 50 mil", "50 mil – 300 mil", "300 mil – 1 millón", "> 1 millón"]
UMBRAL_PEQUENO = 1_000


def resumen(serie: pd.Series) -> dict:
    s = serie.dropna()
    return {
        "n_ciudades": len(s),
        "minimo": s.min(),
        "q1": s.quantile(0.25),
        "mediana": s.median(),
        "q3": s.quantile(0.75),
        "maximo": s.max(),
        "promedio": s.mean(),
    }


def spearman(x: pd.Series, y: pd.Series) -> float:
    """Spearman = Pearson sobre rangos promedio (sin depender de SciPy)."""
    return x.rank(method="average").corr(y.rank(method="average"), method="pearson")


def guardar(df: pd.DataFrame, nombre: str) -> None:
    df.to_csv(OUT / nombre, index=False, float_format="%.4f")
    print(f"  -> outputs/{nombre} ({len(df)} filas)")


def p1(df: pd.DataFrame) -> None:
    """¿Cuánto espacio público tienen las ciudades? Resumen de cada medida."""
    print("\nP1 - Resumen de cada medida por ciudad")
    filas = []
    for nombre, col in MEDIDAS.items():
        filas.append({"medida": nombre, "columna": col,
                      "conjunto": f"todas las ciudades con {col} válido",
                      **resumen(df[col])})
    ambas = df[df["tiene_ambas"]]
    for nombre, col in MEDIDAS.items():
        filas.append({"medida": nombre, "columna": col,
                      "conjunto": "ciudades con ambas medidas",
                      **resumen(ambas[col])})
    t = pd.DataFrame(filas)
    print(t.round(2).to_string(index=False))
    guardar(t, "p1_resumen_medidas.csv")


def p2(df: pd.DataFrame) -> None:
    """¿Las dos medidas cuentan la misma historia a nivel ciudad?"""
    print("\nP2 - Relación entre disponibilidad y acceso (ciudades con ambas)")
    a = df[df["tiene_ambas"]].copy()
    disp, acc = a["SDG1171pct"], a["Pct_Access"]

    corr = pd.DataFrame([
        {"metodo": "spearman", "coeficiente": spearman(disp, acc), "n_ciudades": len(a)},
        {"metodo": "pearson", "coeficiente": disp.corr(acc, method="pearson"), "n_ciudades": len(a)},
    ])
    print(corr.round(4).to_string(index=False))
    guardar(corr, "p2_correlacion.csv")

    # Cuartiles de cada medida (1 = más bajo, 4 = más alto). rank() evita
    # problemas con valores empatados en los bordes de los cuartiles.
    a["cuartil_disponibilidad"] = pd.qcut(disp.rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    a["cuartil_acceso"] = pd.qcut(acc.rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    cruce = pd.crosstab(a["cuartil_disponibilidad"], a["cuartil_acceso"])
    cruce.columns = [f"acceso_Q{c}" for c in cruce.columns]
    cruce = cruce.reset_index().rename(columns={"cuartil_disponibilidad": "disponibilidad_cuartil"})
    cruce["disponibilidad_cuartil"] = "Q" + cruce["disponibilidad_cuartil"].astype(str)
    print(cruce.to_string(index=False))
    guardar(cruce, "p2_cruce_cuartiles.csv")

    # Ciudades discordantes: cuartil superior en una medida e inferior en la otra.
    alta_disp = (a["cuartil_disponibilidad"] == 4) & (a["cuartil_acceso"] == 1)
    alto_acc = (a["cuartil_disponibilidad"] == 1) & (a["cuartil_acceso"] == 4)
    a["discordancia"] = np.select([alta_disp, alto_acc],
                                  ["disponibilidad alta, acceso bajo", "disponibilidad baja, acceso alto"],
                                  default="")
    disc = a[a["discordancia"] != ""][[
        "OID_", "CTR_MN_ISO", "CTR_MN_NM", "UC_NM_MN", "Total_POP",
        "SDG1171pct", "Pct_Access", "discordancia"]].sort_values(
        ["discordancia", "Total_POP"], ascending=[True, False])
    print(disc["discordancia"].value_counts().to_string())
    guardar(disc, "p2_ciudades_discordantes.csv")

    # Cuadrantes según las medianas (para el gráfico de dispersión).
    med_d, med_a = disp.median(), acc.median()
    a["cuadrante"] = np.select(
        [(disp >= med_d) & (acc >= med_a), (disp >= med_d) & (acc < med_a),
         (disp < med_d) & (acc >= med_a)],
        ["ambas altas", "disponibilidad alta, acceso bajo", "disponibilidad baja, acceso alto"],
        default="ambas bajas")
    cuad = a.groupby("cuadrante").agg(n_ciudades=("OID_", "size"),
                                      poblacion=("Total_POP", "sum")).reset_index()
    cuad["pct_ciudades"] = cuad["n_ciudades"] / len(a) * 100
    cuad["mediana_disponibilidad_corte"] = med_d
    cuad["mediana_acceso_corte"] = med_a
    print(cuad.round(2).to_string(index=False))
    guardar(cuad, "p2_cuadrantes.csv")

    # Datos por ciudad para el gráfico de dispersión.
    guardar(a[["OID_", "CTR_MN_ISO", "CTR_MN_NM", "UC_NM_MN", "Total_POP",
               "SDG1171pct", "Pct_Access", "cuartil_disponibilidad",
               "cuartil_acceso", "cuadrante"]], "p2_ciudades.csv")


def p3(df: pd.DataFrame) -> None:
    """¿Cambia el ranking de países según la medida?"""
    print(f"\nP3 - Ranking de países (mismas ciudades, mínimo {MIN_CIUDADES_PAIS} con ambas medidas)")
    a = df[df["tiene_ambas"]]
    paises = a.groupby(["CTR_MN_ISO", "CTR_MN_NM"]).agg(
        n_ciudades_ambas=("OID_", "size"),
        area_km2=("AREA", "sum"),
        area_publica_km2=("AREA_PS", "sum"),
        poblacion=("Total_POP", "sum"),
        poblacion_con_acceso=("Access_POP", "sum"),
    ).reset_index()
    total_ciudades = df.groupby("CTR_MN_ISO").size().rename("n_ciudades_total")
    paises = paises.merge(total_ciudades, on="CTR_MN_ISO", how="left")
    paises["disponibilidad_pct"] = paises["area_publica_km2"] / paises["area_km2"] * 100
    paises["acceso_pct"] = paises["poblacion_con_acceso"] / paises["poblacion"] * 100
    paises["incluido_en_ranking"] = paises["n_ciudades_ambas"] >= MIN_CIUDADES_PAIS

    r = paises[paises["incluido_en_ranking"]].copy()
    r["puesto_disponibilidad"] = r["disponibilidad_pct"].rank(ascending=False, method="min").astype(int)
    r["puesto_acceso"] = r["acceso_pct"].rank(ascending=False, method="min").astype(int)
    # Positivo = el país queda mejor ubicado con la medida de acceso.
    r["cambio_puestos"] = r["puesto_disponibilidad"] - r["puesto_acceso"]
    r["cambio_absoluto"] = r["cambio_puestos"].abs()
    r = r.sort_values("puesto_disponibilidad")

    print(f"Países con ciudades con ambas medidas: {len(paises)}; incluidos en el ranking: {len(r)}")
    print(f"Ciudades cubiertas por el ranking: {r['n_ciudades_ambas'].sum()} de {len(a)}")
    rho = spearman(r["disponibilidad_pct"], r["acceso_pct"])
    print(f"Spearman entre puestos de países: {rho:.4f}")
    print(f"Mediana del cambio absoluto de puestos: {r['cambio_absoluto'].median():.1f}")
    cols = ["CTR_MN_NM", "n_ciudades_ambas", "disponibilidad_pct", "acceso_pct",
            "puesto_disponibilidad", "puesto_acceso", "cambio_puestos"]
    print("Los 10 países que más cambian de puesto:")
    print(r.sort_values("cambio_absoluto", ascending=False)[cols].head(10).round(2).to_string(index=False))

    guardar(r.drop(columns="incluido_en_ranking"), "p3_ranking_paises.csv")
    guardar(paises.sort_values("n_ciudades_ambas", ascending=False), "p3_paises_todos.csv")
    guardar(pd.DataFrame([
        {"indicador": "paises_con_ciudades_con_ambas", "valor": len(paises)},
        {"indicador": "paises_en_ranking", "valor": len(r)},
        {"indicador": "ciudades_en_ranking", "valor": int(r["n_ciudades_ambas"].sum())},
        {"indicador": "spearman_puestos", "valor": rho},
        {"indicador": "mediana_cambio_absoluto_puestos", "valor": r["cambio_absoluto"].median()},
    ]), "p3_resumen.csv")


def p4(df: pd.DataFrame) -> None:
    """¿Depende la imagen del tamaño de la ciudad?"""
    print("\nP4 - Medianas por tamaño de población (ciudades con ambas medidas)")
    a = df[df["tiene_ambas"]].copy()
    # Intervalos [a, b): 50 000 cae en "50 mil – 300 mil", etc.
    a["grupo_tamano"] = pd.cut(a["Total_POP"], CORTES_TAMANO, labels=ETIQUETAS_TAMANO, right=False)
    t = a.groupby("grupo_tamano", observed=False).agg(
        n_ciudades=("OID_", "size"),
        poblacion=("Total_POP", "sum"),
        mediana_disponibilidad=("SDG1171pct", "median"),
        mediana_acceso=("Pct_Access", "median"),
        q1_disponibilidad=("SDG1171pct", lambda s: s.quantile(0.25)),
        q3_disponibilidad=("SDG1171pct", lambda s: s.quantile(0.75)),
        q1_acceso=("Pct_Access", lambda s: s.quantile(0.25)),
        q3_acceso=("Pct_Access", lambda s: s.quantile(0.75)),
    ).reset_index()
    print(t.round(2).to_string(index=False))
    guardar(t, "p4_tamano_ciudad.csv")

    # Contexto del sesgo: cuántas ciudades de cada grupo no tienen acceso.
    todos = df[df["Total_POP"].notna()].copy()
    todos["grupo_tamano"] = pd.cut(todos["Total_POP"], CORTES_TAMANO, labels=ETIQUETAS_TAMANO, right=False)
    cob = todos.groupby("grupo_tamano", observed=False).agg(
        n_ciudades=("OID_", "size"), con_acceso=("tiene_acceso", "sum")).reset_index()
    cob["pct_con_acceso"] = cob["con_acceso"] / cob["n_ciudades"] * 100
    print("Cobertura del dato de acceso por grupo:")
    print(cob.round(1).to_string(index=False))
    guardar(cob, "p4_cobertura_acceso.csv")


def sensibilidad(df: pd.DataFrame) -> None:
    """¿Cambian las medianas si se excluyen centros con < 1 000 habitantes?"""
    print(f"\nSensibilidad - excluir centros con < {UMBRAL_PEQUENO:,} habitantes")
    pequeno = df["Total_POP"] < UMBRAL_PEQUENO
    filas = []
    conjuntos = {
        "disponibilidad válida": (df["tiene_disponibilidad"], "SDG1171pct"),
        "acceso válido": (df["tiene_acceso"], "Pct_Access"),
        "ambas - disponibilidad": (df["tiene_ambas"], "SDG1171pct"),
        "ambas - acceso": (df["tiene_ambas"], "Pct_Access"),
    }
    for nombre, (mask, col) in conjuntos.items():
        con = df.loc[mask, col]
        sin = df.loc[mask & ~pequeno, col]
        filas.append({"conjunto": nombre, "n_con_pequenos": len(con), "n_sin_pequenos": len(sin),
                      "n_excluidos": len(con) - len(sin),
                      "mediana_con_pequenos": con.median(), "mediana_sin_pequenos": sin.median(),
                      "diferencia": sin.median() - con.median()})
    t = pd.DataFrame(filas)
    print(f"Centros con < {UMBRAL_PEQUENO:,} habitantes: {int(pequeno.sum())}")
    print(t.round(3).to_string(index=False))
    guardar(t, "sensibilidad_poblacion_pequena.csv")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    df = pd.read_csv(CLEAN)
    assert len(df) == 13135, "data/clean/ciudades.csv no tiene 13 135 filas"
    print(f"Base: {len(df)} ciudades; disponibilidad {int(df['tiene_disponibilidad'].sum())}; "
          f"acceso {int(df['tiene_acceso'].sum())}; ambas {int(df['tiene_ambas'].sum())}")
    p1(df)
    p2(df)
    p3(df)
    p4(df)
    sensibilidad(df)


if __name__ == "__main__":
    main()
