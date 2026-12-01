import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

from database import guardar_enlace
import requests
from bs4 import BeautifulSoup

url = "https://www.templeton.org/grants"

response = requests.get(
    url,
    headers={
        "User-Agent": "Mozilla/5.0"
    }
)

print("STATUS:", response.status_code)

soup = BeautifulSoup(
    response.text,
    "html.parser"
)

print("\nENLACES RELEVANTES:\n")

palabras = [
    "grant",
    "funding",
    "apply",
    "application",
    "award",
    "research",
    "fellowship",
    "call"
]

enlaces_encontrados = set()

for enlace in soup.find_all("a"):

    href = enlace.get("href")

    if not href:
        continue

    href_lower = href.lower()

    if any(p in href_lower for p in palabras):

        enlaces_encontrados.add(href)

for enlace in sorted(enlaces_encontrados):

    print(enlace)

    guardar_enlace(
        "Templeton Foundation",
        enlace
    )