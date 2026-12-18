"""Etapa 1 - Obtener.

El CSV se descargó manualmente desde NASA Earthdata Search (requiere cuenta
gratuita), así que no se puede descargar por script. Este script:
  1. Copia el CSV original a data/raw/ si todavía no está ahí (sin modificarlo).
  2. Verifica que la copia sea idéntica al original (hash SHA-256).
  3. Lee el archivo crudo y muestra su perfil para comprobar la etapa.

Fuente: CIESIN (Columbia University). 2023. SDG Indicator 11.7.1: Urban Public
Space, Availability and Access, 2023 Release. Palisades, NY: NASA SEDAC.
https://doi.org/10.7927/eavc-4k45. Accedido el 17 de diciembre de 2026.
"""

import hashlib
import shutil
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
NOMBRE = "sdgi-11-7-1-urban-public-space-availability-access-2023-table.csv"
ORIGINAL = RAIZ / NOMBRE
RAW = RAIZ / "data" / "raw" / NOMBRE

COLUMNAS_ESPERADAS = [
    "OID_", "CTR_MN_ISO", "CTR_MN_NM", "UC_NM_MN", "UC_NM_LST", "AREA",
    "AREA_PS", "SDG1171pct", "Total_POP", "Access_POP", "Pct_Access",
    "Shape_Length", "Shape_Area",
]
FALTANTE = -9999


def sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def main() -> None:
    RAW.parent.mkdir(parents=True, exist_ok=True)
    if not RAW.exists():
        if not ORIGINAL.exists():
            raise FileNotFoundError(
                f"No se encuentra {NOMBRE}. Descárgalo desde NASA Earthdata "
                "(DOI 10.7927/eavc-4k45) y colócalo en data/raw/."
            )
        shutil.copy2(ORIGINAL, RAW)
        print(f"Copiado a {RAW.relative_to(RAIZ)}")
    else:
        print(f"Ya existe {RAW.relative_to(RAIZ)}; no se sobrescribe.")

    hash_raw = sha256(RAW)
    print(f"SHA-256 data/raw: {hash_raw}")
    if ORIGINAL.exists():
        hash_orig = sha256(ORIGINAL)
        print(f"SHA-256 original: {hash_orig}")
        print(f"Copia idéntica al original: {hash_raw == hash_orig}")
    print(f"Tamaño: {RAW.stat().st_size} bytes")

    # N/A en UC_NM_MN significa "centro sin nombre", no faltante:
    # se lee todo como texto literal y no se convierte ningún valor a nulo.
    df = pd.read_csv(RAW, keep_default_na=False, na_values=[])

    print("\n--- Perfil del archivo crudo ---")
    print(f"Filas: {len(df)}")
    print(f"Columnas: {df.shape[1]}")
    print(f"Columnas esperadas: {list(df.columns) == COLUMNAS_ESPERADAS}")
    print(f"Países (CTR_MN_ISO): {df['CTR_MN_ISO'].nunique()}")
    print(f"OID_ único: {df['OID_'].is_unique}")
    print(f"Centros sin nombre (UC_NM_MN == 'N/A'): {(df['UC_NM_MN'] == 'N/A').sum()}")

    print("\nValores -9999 por columna:")
    for col in df.select_dtypes("number").columns:
        n = int((df[col] == FALTANTE).sum())
        if n:
            print(f"  {col}: {n}")

    con_nombre = df[df["UC_NM_MN"] != "N/A"]
    grupos = con_nombre.groupby(["CTR_MN_ISO", "UC_NM_MN"]).size()
    repetidos = grupos[grupos > 1]
    print("\nNombres repetidos dentro del mismo país (sin contar 'N/A'):")
    print(f"  combinaciones país + nombre repetidas: {len(repetidos)}")
    print(f"  filas involucradas: {int(repetidos.sum())}")
    print(f"  filas extra: {int(con_nombre.duplicated(subset=['CTR_MN_ISO', 'UC_NM_MN']).sum())}")


if __name__ == "__main__":
    main()
