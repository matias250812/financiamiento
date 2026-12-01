import sys
import os
import re
import requests

from bs4 import BeautifulSoup

sys.path.append(
os.path.dirname(
os.path.dirname(
os.path.abspath(**file**)
)
)
)

from database import guardar_convocatoria

def extraer_fechas(texto):


fechas = []

patron_numerico = r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"
patron_iso = r"\b\d{4}-\d{2}-\d{2}\b"

patron_mes_ingles_1 = (
    r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec"
    r"|january|february|march|april|may|june|july|august"
    r"|september|october|november|december)"
    r"\s+\d{1,2},?\s+\d{4}\b"
)

patron_mes_ingles_2 = (
    r"\b\d{1,2}\s+"
    r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec"
    r"|january|february|march|april|may|june|july|august"
    r"|september|october|november|december)"
    r"\s+\d{4}\b"
)

fechas.extend(re.findall(patron_numerico, texto, flags=re.IGNORECASE))
fechas.extend(re.findall(patron_iso, texto, flags=re.IGNORECASE))
fechas.extend(re.findall(patron_mes_ingles_1, texto, flags=re.IGNORECASE))
fechas.extend(re.findall(patron_mes_ingles_2, texto, flags=re.IGNORECASE))

fecha_inicio = None
fecha_cierre = None

if len(fechas) >= 1:
    fecha_inicio = fechas[0]

if len(fechas) >= 2:
    fecha_cierre = fechas[1]

print("FECHAS ENCONTRADAS:", fechas)

return fecha_inicio, fecha_cierre


def determinar_estado(url, titulo):


texto = (url + " " + titulo).lower()

if "apply" in texto:
    return "Abierta"

if "application" in texto:
    return "Abierta"

if "grant-calendar" in texto:
    return "Calendario"

if "calendar" in texto:
    return "Calendario"

return "Pendiente"


def determinar_area(url, titulo, descripcion):


texto = (
    url + " " +
    titulo + " " +
    descripcion
).lower()

if "health" in texto:
    return "Ciencias de la Vida"

if "biology" in texto:
    return "Ciencias de la Vida"

if "physics" in texto:
    return "Ciencias Físicas"

if "mathematics" in texto:
    return "Matemática"

return "Multidisciplinario"


def extraer_convocatoria(organismo, url):


try:

    response = requests.get(
        url,
        timeout=20,
        headers={
            "User-Agent": "Mozilla/5.0"
        }
    )

    if response.status_code != 200:

        print("No se pudo acceder:", url)
        return

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    titulo = ""

    if soup.title:
        titulo = soup.title.get_text(strip=True)

    descripcion = ""

    meta = soup.find(
        "meta",
        attrs={"name": "description"}
    )

    if meta:
        descripcion = meta.get(
            "content",
            ""
        )

    texto_pagina = soup.get_text(
        separator=" ",
        strip=True
    )

    texto_completo = (
        titulo + " " +
        descripcion + " " +
        texto_pagina
    )

    fecha_inicio, fecha_cierre = extraer_fechas(
        texto_completo
    )

    estado = determinar_estado(
        url,
        titulo
    )

    area = determinar_area(
        url,
        titulo,
        descripcion
    )

    guardar_convocatoria(
        organismo=organismo,
        titulo=titulo,
        descripcion=descripcion,
        url=url,
        area=area,
        estado=estado,
        fecha_inicio=fecha_inicio,
        fecha_cierre=fecha_cierre
    )

    print("Convocatoria extraída.")

except Exception as e:

    print("ERROR:", e)

