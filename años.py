import pandas as pd
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --- CONFIGURACIÓN ---
options = webdriver.ChromeOptions()
# options.add_argument("--headless")
options.add_argument(
    "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36")

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 10)


# --- CARGAR CSV ---
df = pd.read_csv("imdb_con_ratings_final.csv")
if "Year" not in df.columns:
    df["Year"] = None


# --- PARTE 1: FORZAR INGLÉS Y MAPEO MASIVO (TOP 250) ---
def mapeo_masivo_top250():
    print("Configurando IMDb en inglés y escaneando Top 250...")
    driver.get("https://www.imdb.com")
    driver.add_cookie({"name": "lc-main", "value": "en_US", "domain": ".imdb.com"})
    driver.add_cookie({"name": "lc", "value": "en_US", "domain": ".imdb.com"})
    driver.get("https://www.imdb.com/chart/top/")

    dict_temp = {}
    try:
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "li.ipc-metadata-list-summary-item")))
        bloques = driver.find_elements(By.CSS_SELECTOR, "li.ipc-metadata-list-summary-item")
        for b in bloques:
            try:
                t_web = b.find_element(By.CSS_SELECTOR, "h3.ipc-title__text").text
                t_limpio = t_web.split(maxsplit=1)[1] if "." in t_web else t_web
                año = b.find_element(By.CSS_SELECTOR, "span.cli-title-metadata-item").text
                dict_temp[t_limpio.lower().strip()] = año
            except:
                continue
    except Exception as e:
        print(f"Error en mapeo masivo: {e}")
    return dict_temp


# --- PARTE 2: BUSCADOR INDIVIDUAL PARA LOS NA ---
def buscar_año_individual(titulo):
    try:
        query = titulo.replace(" ", "%20")
        # Buscamos solo títulos (tt) de tipo película (ft)
        url = f"https://www.imdb.com/find?q={query}&s=tt&ttype=ft"
        driver.get(url)

        # Localizamos el primer resultado y extraemos el año que está en los metadatos
        # El año es el primer span con esa clase específica dentro del primer resultado
        selector_año = "span.cli-title-metadata-item"
        elemento_año = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector_año)))

        return elemento_año.text
    except:
        return None


# --- EJECUCIÓN ---

# 1. Intentar el camino rápido
dict_años = mapeo_masivo_top250()
count_top = 0
for i, row in df.iterrows():
    t_csv = str(row["Title"]).lower().strip()
    if pd.isna(row["Year"]) and t_csv in dict_años:
        df.at[i, "Year"] = dict_años[t_csv]
        count_top += 1
print(f"Actualizadas {count_top} películas desde el Top 250.")

# 2. Buscar las que faltan (NAs)
filas_na = df[df["Year"].isna()]
print(f"Iniciando búsqueda individual para {len(filas_na)} películas restantes...")

for i, row in df.iterrows():
    if pd.isna(row["Year"]):
        titulo = row["Title"]
        print(f"Buscando año para: {titulo}...")
        año_encontrado = buscar_año_individual(titulo)

        if año_encontrado:
            df.at[i, "Year"] = año_encontrado
            print(f"   -> Año: {año_encontrado}")
        else:
            print("   -> No encontrado")

        time.sleep(1.5)  # Evitar bloqueos

# --- GUARDAR ---
df.to_csv("imdb_con_años_final_completo.csv", index=False)
driver.quit()
print("\n¡Proceso terminado con éxito!")

# Cargar el archivo
df = pd.read_csv("imdb_con_años_final_completo.csv")

# 1. Limpiar la columna 'Revenue'
# Quitamos el símbolo '$', las comas y espacios. Luego convertimos a numérico.
if 'Revenue' in df.columns:
    df['Revenue'] = df['Revenue'].replace(r'[\$,]', '', regex=True)
    # Convertimos a numérico (los errores se vuelven NaN)
    df['Revenue'] = pd.to_numeric(df['Revenue'], errors='coerce')

# 2. Limpiar la columna 'Year'
# Primero nos aseguramos de que no haya strings raros y convertimos a numérico
df['Year'] = pd.to_numeric(df['Year'], errors='coerce')

# Para quitar el .0 y mantener los NA, usamos el tipo de dato 'Int64' de Pandas (con I mayúscula)
# Este tipo permite números enteros y valores nulos simultáneamente.
df['Year'] = df['Year'].astype('Int64')

# 3. Guardar el resultado limpio
df.to_csv("imdb_datos_limpios.csv", index=False)

print("¡Limpieza terminada!")
print(df[['Title', 'Revenue', 'Year']].head()) # Verificación visual