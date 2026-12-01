import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from database import guardar_enlace
from sources.organismos import ORGANISMOS

PALABRAS_CLAVE = [

    "grant",
    "grants",

    "funding",

    "call",
    "calls",

    "proposal",
    "proposals",

    "rfp",

    "award",

    "application",
    "applications",

    "apply",

    "fund",

    "competition",

    "research",

    "fellowship",
    "fellowships",

    "innovation",

    "open-call",

    "opportunity",
    "opportunities"

]

for organismo in ORGANISMOS:
    nombre = organismo["nombre"]
    url = organismo["url"]

    print("\n====================")
    print(nombre)
    print(url)

    try:
        response = requests.get(
            url,
            timeout=20,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )
        print("STATUS:", response.status_code)

        if response.status_code != 200:
            continue

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        enlaces = set()

        for a in soup.find_all("a"):
            href = a.get("href")
            if not href:
                continue

            href = href.strip()

            if href.startswith("#"):
                continue
            if href.startswith("mailto:"):
                continue
            if href.startswith("javascript:"):
                continue

            href = urljoin(url, href)
            href_lower = href.lower()

            if any(palabra in href_lower for palabra in PALABRAS_CLAVE):
                enlaces.add(href)

        print("Enlaces encontrados:", len(enlaces))

        for enlace in sorted(enlaces):
            guardar_enlace(nombre, enlace)

    except Exception as e:
        print("ERROR:", nombre, e)