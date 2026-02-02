import pandas as pd
import numpy as np

CSV_INPUT = "imdb_datos_limpios.csv"
CSV_OUTPUT = "datos_finales.csv"

# ---------- 1. LEER CSV ----------
df = pd.read_csv(CSV_INPUT)

# ---------- 2. LIMPIAR REVENUE ----------
df["Revenue"] = (
    df["Revenue"]
    .astype(str)
    .str.replace(".", "", regex=False)
    .str.replace(",", ".", regex=False)
)

df["Revenue"] = pd.to_numeric(df["Revenue"], errors="coerce")

# ---------- 3. SCRAPING CPI ----------
url = "https://www.usinflationcalculator.com/inflation/consumer-price-index-and-annual-percent-changes-from-1913-to-2008/"
tables = pd.read_html(url)

cpi_raw = tables[0]
cpi_raw.columns = cpi_raw.columns.map(str)

year_col = cpi_raw.columns[0]
cpi_col = cpi_raw.columns[-1]

cpi_table = cpi_raw[[year_col, cpi_col]].copy()
cpi_table.columns = ["Year", "CPI"]

cpi_table["Year"] = pd.to_numeric(cpi_table["Year"], errors="coerce")
cpi_table["CPI"] = pd.to_numeric(cpi_table["CPI"], errors="coerce")

#  LIMPIEZA CLAVE
cpi_table = cpi_table.dropna()
cpi_table = cpi_table[cpi_table["CPI"] > 0]

# Diccionario año → CPI
cpi_by_year = dict(zip(cpi_table["Year"].astype(int), cpi_table["CPI"]))

# CPI más reciente válido
cpi_current = cpi_table.loc[cpi_table["Year"].idxmax(), "CPI"]

# ---------- 4. AJUSTAR REVENUE ----------
def adjust_revenue(row):
    year = row["Year"]
    revenue = row["Revenue"]

    if pd.isna(revenue) or year not in cpi_by_year:
        return np.nan

    return revenue * (cpi_current / cpi_by_year[year])

df["Revenue_Actual"] = df.apply(adjust_revenue, axis=1)

# ---------- 5. LIMPIEZA FINAL ----------
# Eliminar infinitos y NaN
df = df.replace([np.inf, -np.inf], np.nan)
df = df.dropna(subset=["Revenue_Actual"])

# Redondear a 2 decimales
df["Revenue_Actual"] = df["Revenue_Actual"].round(2)
df["Year"] = df["Year"].astype(int)

# ---------- 6. GUARDAR ----------
df.to_csv(CSV_OUTPUT, index=False)

print("CSV generado correctamente, limpio y sin valores inválidos")


