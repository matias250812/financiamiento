import requests
from bs4 import BeautifulSoup

url = "https://wellcome.org/grant-funding"

response = requests.get(url)

print("STATUS:", response.status_code)

soup = BeautifulSoup(response.text, "html.parser")

print("\nTITULO:\n")
print(soup.title.text)

print("\nPRIMEROS 2000 CARACTERES:\n")

texto = soup.get_text(separator=" ", strip=True)

print(texto[:2000])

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

texto = texto.lower()

print("\nPALABRAS CLAVE ENCONTRADAS:\n")

for palabra in palabras_clave:

    cantidad = texto.count(palabra)

    print(f"{palabra}: {cantidad}")