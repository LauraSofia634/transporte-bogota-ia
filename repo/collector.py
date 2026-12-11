"""Módulo de recolección de datos (Selenium).

Recolecta publicaciones sobre el transporte público de Bogotá y las guarda en CSV.
Selenium se importa de forma perezosa para que el módulo pueda probarse sin navegador.
"""
import csv
import re
import time
from datetime import datetime
from urllib.parse import quote

QUERY_DEFAULT = "transporte publico Bogota"


def build_search_url(query: str = QUERY_DEFAULT) -> str:
    """Construye la URL de búsqueda con la consulta codificada."""
    return f"https://twitter.com/search?q={quote(query)}&src=typed_query&f=live"


def clean_text(text: str) -> str:
    """Normaliza espacios y saltos de línea de una publicación."""
    return re.sub(r"\s+", " ", text or "").strip()


def deduplicate(posts):
    """Elimina publicaciones repetidas conservando el orden."""
    seen, result = set(), []
    for p in posts:
        key = clean_text(p).lower()
        if key and key not in seen:
            seen.add(key)
            result.append(clean_text(p))
    return result


def setup_selenium(headless: bool = True, chromedriver_path: str | None = None):
    """Crea el WebDriver de Chrome (Selenium 4; Selenium Manager descarga el driver)."""
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service

    options = Options()
    if headless:
        options.add_argument("--headless=new")  # options.headless está obsoleto
    options.add_argument("--window-size=1366,2000")
    options.add_argument("--lang=es-CO")
    service = Service(chromedriver_path) if chromedriver_path else Service()
    return webdriver.Chrome(service=service, options=options)


def collect_data(driver, url: str, max_posts: int = 100, max_scrolls: int = 15,
                 pause: float = 2.0):
    """Abre la URL, hace scroll y devuelve el texto de hasta `max_posts` publicaciones."""
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.support.ui import WebDriverWait

    driver.get(url)
    WebDriverWait(driver, 15).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "article")))
    posts = []
    for _ in range(max_scrolls):
        posts += [a.text for a in driver.find_elements(By.CSS_SELECTOR, "article")]
        posts = deduplicate(posts)
        if len(posts) >= max_posts:
            break
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(pause)
    return posts[:max_posts]


def save_csv(posts, path: str, source: str = "x"):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "fecha_recoleccion", "fuente", "texto"])
        now = datetime.now().isoformat(timespec="seconds")
        for i, p in enumerate(posts, 1):
            w.writerow([i, now, source, p])


def load_csv(path: str):
    with open(path, newline="", encoding="utf-8") as f:
        return [row["texto"] for row in csv.DictReader(f)]
