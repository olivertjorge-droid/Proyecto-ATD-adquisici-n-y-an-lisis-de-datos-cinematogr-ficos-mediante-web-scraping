import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --- Cargar CSV ---
df = pd.read_csv("imdb_combined_limpio.csv")

# Inicializar Selenium + WebDriver
options = webdriver.ChromeOptions()
options.add_argument("--headless")  # Ejecuta sin abrir ventana
driver = webdriver.Chrome(options=options)


base_search_url = "https://www.boxofficemojo.com/search/?q="


def obtener_worldwide(titulo):
    try:
        query = titulo.replace(" ", "+")
        driver.get(base_search_url + query)

        # 1. Esperar al enlace específico que mencionaste
        # Usamos un selector CSS que busca un <a> con la clase de título y que contenga /title/tt
        wait = WebDriverWait(driver, 5)
        first_result = wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "a.a-size-medium.a-link-normal.a-text-bold[href*='/title/tt']")
        ))

        # Forzamos el click con JS por si hay overlays (publicidad)
        driver.execute_script("arguments[0].click();", first_result)

        # 2. Esperar a que cargue la ficha y buscar el Worldwide
        # El valor Worldwide suele estar en un span con clase 'money'
        # dentro del contenedor 'mojo-worldwide-stats'
        revenue_element = wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".mojo-worldwide-stats .a-section.a-spacing-none .money")
        ))

        # Si hay varios, el de Worldwide suele ser el primero o el que tiene el texto arriba
        # Este XPATH es el más certero para el valor numérico:
        worldwide_value = driver.find_element(By.XPATH,
                                              "//span[contains(text(),'Worldwide')]/following-sibling::span//span[@class='money']")

        return worldwide_value.text

    except Exception as e:
        # Si falla, intentamos un último recurso buscando cualquier span con 'money'
        # que esté cerca de la palabra Worldwide
        try:
            return driver.find_element(By.XPATH,
                                       "//span[contains(text(),'Worldwide')]/parent::div//span[@class='money']").text
        except:
            return None


# --- Rellenar NA ---


for i, row in df.iterrows():
    if pd.isna(row["Revenue"]):
        titulo = row["Title"]
        print(f"Buscando: {titulo}")
        revenue = obtener_worldwide(titulo)
        if revenue:
            df.at[i, "Revenue"] = revenue
            print(f"-> Encontrado: {revenue}")
        else:
            print("-> No se encontró o error")

# Guardar resultados en un nuevo CSV
df.to_csv("peliculas_revenue_completado.csv", index=False)

driver.quit()
print("Proceso terminado")
