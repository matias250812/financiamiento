import requests
from bs4 import BeautifulSoup


def analizar_pagina(nombre, url):

    try:

        response = requests.get(
            url,
            timeout=15,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        
        if response.status_code != 200:

            return {
                "organismo": nombre,
                "url": url,
                "status": response.status_code,
                "palabras_clave": 0,
                "parece_convocatoria": False
            }

        soup = BeautifulSoup(response.text, "html.parser")

        texto = soup.get_text(
            separator=" ",
            strip=True
        )
        print("\nPRIMEROS 500 CARACTERES:\n")
        print(texto[:500])

        palabras_clave = [
            "grant",
            "funding",
            "apply",
            "application",
            "research",
            "award",
            "fellowship",
            "call"
        ]

        total_palabras = 0

        texto = texto.lower()

        for palabra in palabras_clave:
            total_palabras += texto.count(palabra)

        return {
            "organismo": nombre,
            "url": url,
            "status": response.status_code,
            "palabras_clave": total_palabras,
            "parece_convocatoria": total_palabras > 10
        }

    except Exception as e:

        return {
            "organismo": nombre,
            "url": url,
            "status": "ERROR",
            "error": str(e),
            "palabras_clave": 0,
            "parece_convocatoria": False
        }