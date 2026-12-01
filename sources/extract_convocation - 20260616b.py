import sys
import os
import re

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

import requests
from bs4 import BeautifulSoup
from database import guardar_convocatoria


def fecha_valida(fecha):

    if not fecha:
        return False

    años = re.findall(
        r"(20\d{2})",
        fecha
    )

    if años:

        año = int(años[0])

        return año >= 2025

    año_corto = re.findall(
        r"\d{1,2}[/-]\d{1,2}[/-](\d{2})",
        fecha
    )

    if año_corto:

        año = int(año_corto[0])

        if año < 50:
            año += 2000
        else:
            año += 1900

        return año >= 2025

    return False


def extraer_fechas(texto):

    fechas = []

    # =========================
    # FORMATOS DE FECHA
    # =========================

    patron_numerico = r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"

    patron_iso = r"\b\d{4}-\d{2}-\d{2}\b"

    patron_mes_ingles_1 = (
        r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec"
        r"|january|february|march|april|june|july|august"
        r"|september|october|november|december)"
        r"\s+\d{1,2},?\s+\d{4}\b"
    )

    patron_mes_ingles_2 = (
        r"\b\d{1,2}\s+"
        r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec"
        r"|january|february|march|april|june|july|august"
        r"|september|october|november|december)"
        r"\s+\d{4}\b"
    )

    # =========================
    # BUSQUEDA GENERAL
    # =========================

    fechas.extend(
        re.findall(
            patron_numerico,
            texto,
            flags=re.IGNORECASE
        )
    )

    fechas.extend(
        re.findall(
            patron_iso,
            texto,
            flags=re.IGNORECASE
        )
    )

    fechas.extend(
        re.findall(
            patron_mes_ingles_1,
            texto,
            flags=re.IGNORECASE
        )
    )

    fechas.extend(
        re.findall(
            patron_mes_ingles_2,
            texto,
            flags=re.IGNORECASE
        )
    )

    texto_lower = texto.lower()

    # =========================
    # DETECCION CONTEXTUAL
    # =========================

    inicio_match = re.search(
        r"(open|opens|opening date|call opens|launch date).*?("
        + patron_mes_ingles_1
        + r"|"
        + patron_mes_ingles_2
        + r"|"
        + patron_numerico
        + r"|"
        + patron_iso
        + r")",
        texto_lower,
        flags=re.IGNORECASE | re.DOTALL
    )

    cierre_match = re.search(
        r"(deadline|closing date|application deadline|submission deadline|applications due|due date).*?("
        + patron_mes_ingles_1
        + r"|"
        + patron_mes_ingles_2
        + r"|"
        + patron_numerico
        + r"|"
        + patron_iso
        + r")",
        texto_lower,
        flags=re.IGNORECASE | re.DOTALL
    )

    fecha_inicio = None
    fecha_cierre = None

    if inicio_match:
        print("MATCH INICIO =", inicio_match.group(0))
        fecha_inicio = inicio_match.group(2)

    if cierre_match:
        print("MATCH CIERRE =", cierre_match.group(0))
        fecha_cierre = cierre_match.group(2)

    # =========================
    # FECHAS VALIDAS (>= 2025)
    # =========================

    fechas_validas = []
    # eliminar duplicados conservando orden

    fechas_validas = list(
        dict.fromkeys(fechas_validas)
    )
    for f in fechas:
        if fecha_valida(f):
            fechas_validas.append(f)

    print("\n===== FECHAS VALIDAS =====")
    for f in fechas_validas:
        print(" >", f)
    print("=========================\n")

    if not fecha_inicio and len(fechas_validas) >= 1:
        fecha_inicio = fechas_validas[0]

    if not fecha_cierre and len(fechas_validas) >= 2:
        fecha_cierre = fechas_validas[-1]

    if (
        fecha_inicio
        and fecha_cierre
        and fecha_inicio.lower() == fecha_cierre.lower()
    ):
        fecha_inicio = None
    print("FECHAS ENCONTRADAS:", fechas)

    print("\n===== FECHAS DETECTADAS =====")
    print("TOTAL FECHAS =", len(fechas))
    for f in fechas:
        print(" >", f)
    print("=============================\n")

    # =========================
    # FILTRO DE FECHAS ANTIGUAS
    # =========================

    if not fecha_valida(fecha_inicio):
        fecha_inicio = None

    if not fecha_valida(fecha_cierre):
        fecha_cierre = None

    print("FECHA INICIO =", fecha_inicio)
    print("FECHA CIERRE =", fecha_cierre)

    # =========================
    # CORRECCION:
    # MISMA FECHA EN INICIO Y CIERRE
    # =========================

    if (
        fecha_inicio
        and fecha_cierre
        and fecha_inicio == fecha_cierre
    ):
        fecha_inicio = None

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
    if "faq" in texto:
        return "Información"
    if "database" in texto:
        return "Histórica"
    if "featured-grants" in texto:
        return "Histórica"
    return "Pendiente"


def determinar_area(url, titulo, descripcion):
    texto = (url + " " + titulo + " " + descripcion).lower()
    if "life-sciences" in texto:
        return "Ciencias de la Vida"
    if "biology" in texto:
        return "Ciencias de la Vida"
    if "health" in texto:
        return "Ciencias de la Vida"
    if "physical-sciences" in texto:
        return "Ciencias Físicas"
    if "physics" in texto:
        return "Ciencias Físicas"
    if "mathematical" in texto:
        return "Matemática"
    if "mathematics" in texto:
        return "Matemática"
    if "religion" in texto:
        return "Religión y Sociedad"
    if "theology" in texto:
        return "Religión y Sociedad"
    if "public-engagement" in texto:
        return "Comunicación Científica"
    if "communication" in texto:
        return "Comunicación Científica"
    if "character" in texto:
        return "Ciencias Sociales"
    if "virtue" in texto:
        return "Ciencias Sociales"
    if "freedom" in texto:
        return "Economía y Sociedad"
    if "free-markets" in texto:
        return "Economía y Sociedad"
    return "Multidisciplinario"


def extraer_convocatoria(organismo, url):
    print("ENTRE A extraer_convocatoria")
    try:
        print("PASO 1")
        response = requests.get(
            url,
            timeout=20,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        print("PASO 2")
        if response.status_code != 200:
            print("No se pudo acceder:", url)
            return
        print("PASO 3")
        soup = BeautifulSoup(response.text, "html.parser")
        print("PASO 4")

        titulo = ""
        if soup.title:
            titulo = soup.title.get_text(strip=True)
        print("PASO 5")
        print("TITULO =", titulo)

        descripcion = ""
        meta = soup.find("meta", attrs={"name": "description"})
        if meta:
            descripcion = meta.get("content", "")

        # =========================
        # DESCARTAR PAGINAS QUE NO
        # SON CONVOCATORIAS
        # =========================

        texto_control = (
            titulo + " " + descripcion
        ).lower()

# =========================
# SCORE DE CONVOCATORIA
# =========================

score = 0

palabras_positivas = [

    "call",

    "proposal",
    "proposals",

    "grant",
    "grants",

    "funding",

    "application",
    "apply",

    "award",

    "competition",

    "fellowship",
    "fellowships",

    "research funding",

    "open call",

    "request for proposals",

    "rfp"
]

for palabra in palabras_positivas:

    if palabra in texto_control:
        score += 1

        palabras_excluir = [

            "dashboard",
            "database",
            "demographics",

            "award winners",
            "past awards",

            "archive",
            "archives",

            "annual report",

            "faq",
            "faqs",

            #"board of directors",

            #"former members",

            #"staff",

            #"mission"

        ]
palabras_negativas = [

    "dashboard",

    "database",

    "award search",

    "search",

    "contact",

    "who to contact",

    "manage your award",

    "request a change",

    "report your outcomes",

    "homepage",

    "home page",

    "news",

    "news article",

    "podcast",

    "blog",

    "annual report",

    "archives",

    "archive",

    "faq",

    "faqs"
]
for palabra in palabras_negativas:

    if palabra in texto_control:
        score -= 2
print("SCORE =", score)


        if any(
            palabra in texto_control
            for palabra in palabras_excluir
        ):

            print(
                "DESCARTADA:",
                titulo
            )

            return

        print("META =", meta)
        print("DESCRIPCION =", descripcion)

        print("\n===================================")
        print("ORGANISMO:", organismo)
        print("URL:", url)
        print("TITULO:", titulo)
        print("DESCRIPCION:", descripcion)
        print("===================================\n")

if score <= 0:

    print(
        "DESCARTADA POR SCORE:",
        titulo
    )

    return
        texto_pagina = soup.get_text(
            separator=" ",
            strip=True
        )

        texto_completo = (
            titulo + " " +
            descripcion + " " +
            texto_pagina
        )

        print("\nLONGITUD TEXTO:", len(texto_completo))
        print(texto_completo[:1000])
        print("\n")

        fecha_inicio, fecha_cierre = extraer_fechas(texto_completo)
        print("FECHA INICIO =", fecha_inicio)
        print("FECHA CIERRE =", fecha_cierre)
        estado = determinar_estado(url, titulo)
        area = determinar_area(url, titulo, descripcion)
        print("ESTADO =", estado)
        print("AREA =", area)
        print("VOY A GUARDAR:", titulo)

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