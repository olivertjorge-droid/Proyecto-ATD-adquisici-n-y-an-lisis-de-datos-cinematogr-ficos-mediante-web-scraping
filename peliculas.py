from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import csv
import pandas as pd


options = Options()
options.add_argument("--start-maximized")
# options.add_argument("--headless")  # Descomenta si no quieres abrir ventana

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 15)

# Forzar idioma inglés
driver.get("https://www.imdb.com/")
driver.add_cookie({"name": "lc-main", "value": "en_US"})
driver.add_cookie({"name": "lc", "value": "en_US"})

##########################
# 1️⃣ Scraper de Top 250 #
##########################
driver.get("https://www.imdb.com/chart/top/")

wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "h3.ipc-title__text")))

# Obtener títulos y ratings
titulos_top = driver.find_elements(By.CSS_SELECTOR, "h3.ipc-title__text")
ratings_top = driver.find_elements(By.CSS_SELECTOR, "span.ipc-rating-star--rating")

top_ratings = {}
for t, r in zip(titulos_top, ratings_top):
    top_ratings[t.text.strip()] = r.text.strip()

##############################
# 2️⃣ Scraper de recaudación #
##############################
driver.get("https://www.imdb.com/list/ls098063263/")

wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "h3.ipc-title__text")))

# Obtener títulos y recaudaciones
titulos_sales = driver.find_elements(By.CSS_SELECTOR, "h3.ipc-title__text")
recaudaciones = driver.find_elements(
    By.XPATH,
    "//span[contains(text(),'Worldwide Lifetime Gross')]/strong"
)

sales_dict = {}
for t, r in zip(titulos_sales, recaudaciones):
    sales_dict[t.text.strip()] = r.text.strip()

driver.quit()

##################################
# 3️⃣ Unir ambos scrapers por título
##################################
all_titles = set(top_ratings.keys()).union(set(sales_dict.keys()))

combined_data = []
for title in all_titles:
    rating = top_ratings.get(title, "N/A")
    revenue = sales_dict.get(title, "N/A")
    combined_data.append({
        "Title": title,
        "Rating": rating,
        "Revenue": revenue
    })

##################################
# 4️⃣ Guardar en CSV
##################################
with open("imdb_combined.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["Title", "Rating", "Revenue"])
    writer.writeheader()
    for row in combined_data:
        writer.writerow(row)

# Cargar el CSV
df = pd.read_csv("imdb_combined.csv")

# Eliminar el número y el punto al inicio de cada título
df['Title'] = df['Title'].str.replace(r'^\d+\.\s*', '', regex=True)

# Guardar el CSV limpio
df.to_csv("imdb_combined_limpio.csv", index=False)

print("CSV generado: imdb_combined_limpio.csv")

