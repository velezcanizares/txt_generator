import os
import re
from datetime import datetime
import pandas as pd


# =========================
# CONFIG
# =========================
INPUT_DIR = r"C:\Users\f75692\OneDrive - BNP Paribas\ETO-CL - Cierre-COP\Cierre\MV\CARTOLA\CARTOLA\TXT\01-2026"
INPUT_FILE = "TABLA_TXT_RESPALDO_ENERO26.xlsx"

OUTPUT_DIR = r"C:\Users\f75692\OneDrive - BNP Paribas\ETO-CL - Cierre-COP\Cierre\MV\CARTOLA\CARTOLA\TXT\01-2026\TXT"

PREFIX = "Archivo_Prefacturacion_"


# =========================
# HELPERS
# =========================
def sanitize_for_filename(value):
    if value is None:
        return "SIN_VALOR"

    s = str(value).strip()

    # espacios → underscore
    s = re.sub(r"\s+", "_", s)

    # quitar caracteres inválidos Windows
    s = re.sub(r'[\\/:*?"<>|]+', "", s)

    # colapsar underscores
    s = re.sub(r"_+", "_", s)

    return s if s else "SIN_VALOR"


# =========================
# MAIN
# =========================
def main():

    input_path = os.path.join(INPUT_DIR, INPUT_FILE)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # IMPORTANTE: keep_default_na=False evita que "NA" se convierta en NaN
    df = pd.read_excel(input_path, dtype=str, keep_default_na=False)

    # normalizar arc_tipodocumento
    df["arc_tipodocumento"] = df["arc_tipodocumento"].astype(str).str.strip()
    df.loc[df["arc_tipodocumento"].eq(""), "arc_tipodocumento"] = "NA"

    required_cols = ["arc_tipodocumento", "arc_socio", "arc_compania", "TXT_RESPALDO"]
    missing = [c for c in required_cols if c not in df.columns]

    if missing:
        raise ValueError(f"Faltan columnas requeridas: {missing}")

    # fecha ejecución
    run_date = datetime.now().strftime("%Y%m%d")

    # mantener orden original
    df["_row_order"] = range(len(df))

    group_cols = ["arc_tipodocumento", "arc_socio", "arc_compania"]

    for (tipodoc, socio, compania), g in df.groupby(group_cols, sort=False):

        g = g.sort_values("_row_order", kind="stable")

        lines = g["TXT_RESPALDO"].dropna().astype(str).tolist()

        if not lines:
            continue

        tipodoc_s = sanitize_for_filename(tipodoc)
        socio_s = sanitize_for_filename(socio)
        compania_s = sanitize_for_filename(compania)

        filename = f"{PREFIX}{run_date}_{compania_s}_{socio_s}_{tipodoc_s}.txt"
        out_path = os.path.join(OUTPUT_DIR, filename)

        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines))

        print(f"OK -> {filename} ({len(lines)} líneas)")

    print("\nProceso terminado.")


# =========================
# RUN
# =========================
if __name__ == "__main__":
    main()
