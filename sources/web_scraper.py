import requests
from bs4 import BeautifulSoup


def obtener_web():

    resultados = []

    url = "https://www.grants.gov/search-results-detail/"

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    try:

        response = requests.get(url, headers=headers, timeout=10)

        soup = BeautifulSoup(response.text, "html.parser")

        links = soup.find_all("a")

        for link in links[:10]:

            titulo = link.get_text(strip=True)

            href = link.get("href")

            if titulo and href:

                resultados.append({

                    "titulo": titulo,

                    "link": href,

                    "fecha": "Sin fecha",

                    "summary": ""

                })

    except Exception as e:

        print("ERROR SCRAPER:", e)

    return resultados