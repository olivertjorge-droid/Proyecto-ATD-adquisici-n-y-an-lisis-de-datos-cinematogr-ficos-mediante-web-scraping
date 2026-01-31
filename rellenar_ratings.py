import pandas as pd
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --- CONFIGURACIÓN DE SELENIUM ---
options = webdriver.ChromeOptions()
# options.add_argument("--headless") # Descomenta para ejecutar en segundo plano
options.add_argument("--start-maximized")

options.add_argument(
    "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36")

driver = webdriver.Chrome(options=options)

wait = WebDriverWait(driver, 15)

# --- CARGAR CSV ---
df = pd.read_csv("peliculas_revenue_completado.csv")


def obtener_rating_imdb(titulo):
    try:
        # 1. Búsqueda directa en IMDb filtrando por largometrajes (ft)
        query = titulo.replace(" ", "%20")
        url = f"https://www.imdb.com/find?q={query}&s=tt&ttype=ft"
        driver.get(url)

        # 2. Clic en el link usando la clase exacta que me pasaste
        # Buscamos el enlace que envuelve el h3
        selector_link = "a.ipc-title-link-wrapper"
        primer_resultado = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector_link)))
        primer_resultado.click()

        # 3. Extraer la nota dentro de la ficha de la película
        # Usamos el data-testid que es el estándar más estable de la página actual
        selector_nota = '[data-testid="hero-rating-bar__aggregate-rating__score"] > span:first-child'

        nota_elemento = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector_nota)))

        return nota_elemento.text

    except Exception as e:
        # Si algo falla (ej. la búsqueda no dio resultados), retornamos None
        return None


# --- BUCLE DE PROCESAMIENTO ---
total_filas = len(df[df["Rating"].isna()])
print(f"Iniciando extracción. Quedan {total_filas} películas por calificar...")

contador = 0
for i, row in df.iterrows():
    if pd.isna(row["Rating"]):
        titulo = row["Title"]
        contador += 1
        print(f"[{contador}/{total_filas}] Buscando: {titulo}")

        nota = obtener_rating_imdb(titulo)

        if nota:
            df.at[i, "Rating"] = nota
            print(f"   -> Nota: {nota}")
        else:
            print("   -> No se encontró el rating.")

        # Guardado preventivo cada 10 registros
        if contador % 10 == 0:
            df.to_csv("progreso_ratings.csv", index=False)
            print("...Progreso guardado automáticamente...")

        # Pausa para evitar bloqueos
        time.sleep(2)

# --- GUARDAR RESULTADOS FINALES ---
df.to_csv("imdb_con_ratings_final.csv", index=False)
driver.quit()
print("\n¡Todo listo! Archivo guardado: imdb_con_ratings_final.csv")