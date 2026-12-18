"""Etapa 2 - Limpiar.

Aplica las reglas de limpieza de datos.md al CSV crudo y guarda:
  - data/clean/ciudades.csv           datos limpios (todas las filas)
  - outputs/limpieza_registros.csv    registros antes y después de la limpieza
  - outputs/limpieza_cambios.csv      cuántos valores modificó cada regla

No se elimina ninguna fila. Cada análisis filtra según la medida que necesita.
"""

from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
RAW = RAIZ / "data" / "raw" / "sdgi-11-7-1-urban-public-space-availability-access-2023-table.csv"
CLEAN = RAIZ / "data" / "clean" / "ciudades.csv"
OUTPUTS = RAIZ / "outputs"
FALTANTE = -9999
NUMERICAS = ["AREA", "AREA_PS", "SDG1171pct", "Total_POP", "Access_POP",
             "Pct_Access", "Shape_Length", "Shape_Area"]


def main() -> None:
    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    OUTPUTS.mkdir(parents=True, exist_ok=True)

    # Regla 1: leer todo literal, para que "N/A" no se convierta en nulo.
    df = pd.read_csv(RAW, keep_default_na=False, na_values=[])
    filas_bruto = len(df)
    cambios = []

    sin_nombre = df["UC_NM_MN"] == "N/A"
    df.loc[sin_nombre, "UC_NM_MN"] = "Sin nombre"
    cambios.append(("UC_NM_MN 'N/A' -> 'Sin nombre'", int(sin_nombre.sum())))

    # Regla 2: -9999 -> NaN en columnas numéricas.
    for col in NUMERICAS:
        n = int((df[col] == FALTANTE).sum())
        if n:
            df[col] = df[col].replace(FALTANTE, np.nan)
            cambios.append((f"{col}: -9999 -> NaN", n))

    # Regla 3: recortar errores de redondeo.
    for col in ["SDG1171pct", "Pct_Access"]:
        fuera = (df[col] > 100) | (df[col] < 0)
        cambios.append((f"{col}: recortado a [0, 100]", int(fuera.sum())))
        df[col] = df[col].clip(lower=0, upper=100)

    fuera = df["AREA_PS"] > df["AREA"]
    cambios.append(("AREA_PS recortado a AREA", int(fuera.sum())))
    df.loc[fuera, "AREA_PS"] = df.loc[fuera, "AREA"]

    fuera = df["Access_POP"] > df["Total_POP"]
    cambios.append(("Access_POP recortado a Total_POP", int(fuera.sum())))
    df.loc[fuera, "Access_POP"] = df.loc[fuera, "Total_POP"]

    # Regla 4: indicadores de qué medidas tiene cada fila.
    df["tiene_disponibilidad"] = df["SDG1171pct"].notna()
    df["tiene_acceso"] = df["Pct_Access"].notna()
    df["tiene_ambas"] = df["tiene_disponibilidad"] & df["tiene_acceso"]

    # Regla 6: guardar.
    df.to_csv(CLEAN, index=False)

    registros = pd.DataFrame([
        ("En bruto (data/raw)", filas_bruto),
        ("Limpio (data/clean/ciudades.csv)", len(df)),
        ("Con disponibilidad válida (SDG1171pct)", int(df["tiene_disponibilidad"].sum())),
        ("Con acceso válido (Pct_Access)", int(df["tiene_acceso"].sum())),
        ("Con ambas medidas válidas", int(df["tiene_ambas"].sum())),
    ], columns=["conjunto", "registros"])
    registros.to_csv(OUTPUTS / "limpieza_registros.csv", index=False)
    pd.DataFrame(cambios, columns=["regla", "valores_modificados"]).to_csv(
        OUTPUTS / "limpieza_cambios.csv", index=False)

    # --- Comprobaciones (criterios de aceptación de especificacion.md) ---
    releido = pd.read_csv(CLEAN)
    print("--- Registros ---")
    print(registros.to_string(index=False))
    print("\n--- Valores modificados por regla ---")
    print(pd.DataFrame(cambios, columns=["regla", "valores_modificados"]).to_string(index=False))

    checks = {
        "Filas antes == después (13 135)": filas_bruto == len(releido) == 13135,
        "Sin -9999 en columnas numéricas": not (releido[NUMERICAS] == FALTANTE).any().any(),
        "OID_ sin duplicados": releido["OID_"].is_unique,
        "SDG1171pct en [0, 100]": releido["SDG1171pct"].dropna().between(0, 100).all(),
        "Pct_Access en [0, 100]": releido["Pct_Access"].dropna().between(0, 100).all(),
        "AREA_PS <= AREA": (releido["AREA_PS"] <= releido["AREA"]).where(releido["AREA_PS"].notna(), True).all(),
        "Access_POP <= Total_POP": (releido["Access_POP"] <= releido["Total_POP"]).where(releido["Access_POP"].notna() & releido["Total_POP"].notna(), True).all(),
        "873 'Sin nombre' conservados": int((releido["UC_NM_MN"] == "Sin nombre").sum()) == 873,
        "Ningún nombre de ciudad nulo": releido["UC_NM_MN"].notna().all(),
        "Disponibilidad válida = 13 049": int(releido["tiene_disponibilidad"].sum()) == 13049,
        "Acceso válido = 8 873": int(releido["tiene_acceso"].sum()) == 8873,
        "Ambas válidas = 8 873": int(releido["tiene_ambas"].sum()) == 8873,
    }
    print("\n--- Comprobaciones ---")
    for nombre, ok in checks.items():
        print(f"[{'OK' if ok else 'FALLA'}] {nombre}")

    # --- Coherencia interna (informativo, útil para agregar por país en P3) ---
    a = releido[releido["tiene_ambas"]]
    disp_calc = a["AREA_PS"] / a["AREA"] * 100
    acc_calc = a["Access_POP"] / a["Total_POP"] * 100
    print("\n--- Coherencia interna (filas con ambas medidas) ---")
    print(f"Máx |SDG1171pct - AREA_PS/AREA*100|: {(a['SDG1171pct'] - disp_calc).abs().max():.6f}")
    print(f"Máx |Pct_Access - Access_POP/Total_POP*100|: {(a['Pct_Access'] - acc_calc).abs().max():.6f}")
    print(f"Filas con ambas medidas pero Total_POP faltante: {int(a['Total_POP'].isna().sum())}")
    print(f"Filas con Total_POP faltante (total): {int(releido['Total_POP'].isna().sum())}")
    print(f"Filas con disponibilidad faltante que sí tienen acceso: {int((~releido['tiene_disponibilidad'] & releido['tiene_acceso']).sum())}")

    if not all(checks.values()):
        raise SystemExit("Alguna comprobación falló.")


if __name__ == "__main__":
    main()
