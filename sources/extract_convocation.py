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

from dateutil import parser

def normalizar_fecha(fecha):

    if not fecha:
        return None

    try:
        return parser.parse(
            fecha,
            dayfirst=True,
            fuzzy=True
        )
    except Exception:
        return None
def extraer_fechas(texto):
    
    fecha_inicio = None
    fecha_cierre = None

    apertura_detectada = False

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

    patron_mes_ano = (
        r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec"
        r"|january|february|march|april|may|june|july|august"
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
            patron_mes_ano,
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

    patron_fecha = (
        patron_mes_ingles_1
        + r"|"
        + patron_mes_ingles_2
        + r"|"
        + patron_mes_ano
        + r"|"
        + patron_numerico
        + r"|"
        + patron_iso
    )
    print("\n=== TEXTO INICIAL ===")
    print(texto_lower[:3000])
    print("=====================\n")

    inicio_match = re.search(
        r"(open call|"
        r"call for proposals|"
        r"call opens|"
        r"application opens|"
        r"applications open|"
        r"applications are now open|"
        r"applications now open|"
        r"open for applications|"
        r"now accepting applications|"
        r"accepting applications|"
        r"applications open for|"
        r"call is now open|"
        r"submissions open|"
        r"proposal submission opens|"
        r"competition opens|"
        r"now accepting proposals|"
        r"accepting proposals|"
        r"competition opens|"
        r"competition launched|"
        r"launched its first competition|"
        r"opening date|"
        r"launch date)"
        r".{0,120}?"
        r"("
        + patron_mes_ingles_1
        + r"|"
        + patron_mes_ingles_2
        + r"|"
        + patron_mes_ano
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
        apertura_detectada = True

        print("MATCH APERTURA =", inicio_match.group(0))
        fecha_inicio = inicio_match.group(2)
        print("GRUPO 2 =", inicio_match.group(2))
    if not fecha_inicio:

        apertura_simple = re.search(
        r"(applications open|"
        r"applications are now open|"
        r"now accepting applications|"
        r"open for applications|"
        r"applications open for)",
        texto_lower,
        flags=re.IGNORECASE
    )

        apertura_detectada = True

    if apertura_simple:

        print("APERTURA DETECTADA SIN FECHA")

        print("DESPUES DEL MATCH")
        print("fecha_inicio =", fecha_inicio)
        print("fecha_cierre =", fecha_cierre)

    if cierre_match:
        print("MATCH CIERRE =", cierre_match.group(0))
        fecha_cierre = cierre_match.group(2)

    # =========================
    # FECHAS VALIDAS (>= 2025)
    # =========================

    fechas_validas = []
    # eliminar duplicados conservando orden

    fechas_validas = []

    for f in fechas:
        if fecha_valida(f):
            fechas_validas.append(f)
  
    fechas_validas = list(dict.fromkeys(fechas_validas))


    print("\n===== FECHAS VALIDAS =====")
    for f in fechas_validas:
        print(" >", f)
    print("=========================\n")
    print("ANTES DEL FALLBACK")
    print("fecha_inicio =", fecha_inicio)
    print("fecha_cierre =", fecha_cierre)
    
    if not fecha_inicio:

        print("NO SE ENCONTRO APERTURA")

        print("\n===== CONTEXTO APERTURA =====")

        for patron in [
            "applications",
            "application",
            "apply",
            "proposal",
            "proposals",
            "grant",
            "funding"
        ]:

            pos = texto_lower.find(patron)

            if pos != -1:

                print(
                    texto_lower[
                        max(0, pos-80):
                        min(len(texto_lower), pos+150)
                    ]
                )

                print("-----")

        print("============================\n")
   
    if not fecha_inicio and len(fechas_validas) >= 1:
       fecha_inicio = fechas_validas[0]
       print("FALLBACK INICIO =", fecha_inicio)
  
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
    print("ANTES DEL FILTRO")
    print("fecha_inicio =", fecha_inicio)
    print("fecha_cierre =", fecha_cierre)
    # =========================
    # FILTRO DE FECHAS ANTIGUAS
    # =========================

    if not fecha_valida(fecha_inicio):
        fecha_inicio = None

    if not fecha_valida(fecha_cierre):
        fecha_cierre = None

    print("ANTES DE COMPARAR")
    print("FECHA INICIO =", fecha_inicio)
    print("FECHA CIERRE =", fecha_cierre)

# =========================
# CORREGIR FECHAS INVERTIDAS
# =========================

    fi = normalizar_fecha(fecha_inicio)
    fc = normalizar_fecha(fecha_cierre)

    if fi and fc:

        if fi > fc:

            print("FECHAS INVERTIDAS DETECTADAS")

            fecha_inicio, fecha_cierre = (
                fecha_cierre,
                fecha_inicio
            )

            print("CORREGIDO")
            print("NUEVO INICIO =", fecha_inicio)
            print("NUEVO CIERRE =", fecha_cierre)

# =========================
# MISMA FECHA
# =========================

    if (
        fecha_inicio
        and fecha_cierre
        and fecha_inicio == fecha_cierre
    ):
        fecha_inicio = None
# =========================
# VALIDAR ORDEN CRONOLOGICO
# =========================

    if fecha_inicio and fecha_cierre:

        try:
   
            fi = normalizar_fecha(fecha_inicio)
            fc = normalizar_fecha(fecha_cierre)

            if fc < fi:

                print(
                    "FECHAS INVERTIDAS:",
                    fecha_inicio,
                    fecha_cierre
                )

                fecha_inicio = None

        except Exception:
            pass
  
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

    return (
    fecha_inicio,
    fecha_cierre,
    apertura_detectada
)



def determinar_estado(url, titulo):

    texto = (url + " " + titulo).lower()

    # =========================
    # CONVOCATORIAS ACTIVAS
    # =========================

    if "applications open" in texto:
        return "Activa"
    if "now accepting applications" in texto:
        return "Activa"

    if "open for applications" in texto:
        return "Activa"

    if "open call" in texto:
        return "Activa"

    if "call for proposals" in texto:
        return "Activa"

    if "apply now" in texto:
        return "Activa"

    if "application open" in texto:
        return "Activa"

    if "applications open" in texto:
        return "Activa"

    if "apply" in texto:
        return "Activa"

    if "application" in texto:
        return "Activa"

    # =========================
    # PROXIMAS CONVOCATORIAS
    # =========================

    if "new grant program" in texto:
        return "Próxima"

    if "launching" in texto:
        return "Próxima"

    if "coming soon" in texto:
        return "Próxima"

    if "announced" in texto:
        return "Próxima"

    if "upcoming" in texto:
        return "Próxima"

    # =========================
    # CALENDARIOS
    # =========================

    if "grant-calendar" in texto:
        return "Calendario"

    if "calendar" in texto:
        return "Calendario"

    # =========================
    # INFORMACION / GUIAS
    # =========================

    if "faq" in texto:
        return "Información"

    if "faqs" in texto:
        return "Información"

    if "guidance" in texto:
        return "Información"

    if "reporting" in texto:
        return "Información"

    if "compliance" in texto:
        return "Información"

    if "eligibility" in texto:
        return "Información"

    if "grant management" in texto:
        return "Información"

    if "management & reporting" in texto:
        return "Información"

    if "application review process" in texto:
        return "Información"

    # =========================
    # HISTORICAS
    # =========================

    if "database" in texto:
        return "Histórica"

    if "featured-grants" in texto:
        return "Histórica"

    if "archive" in texto:
        return "Histórica"

    if "archives" in texto:
        return "Histórica"

    # =========================
    # NO CLASIFICADA
    # =========================

    return "Revisar"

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


def extraer_convocatoria(organismo, url, estadisticas):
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

        titulo_lower = titulo.lower()

        titulos_bloqueados = [

            "grant opportunities",
            "funding opportunities",
            "grant calendar",
            "open opportunities",
            "all grants",
            "all opportunities",
            "grant management",
            "reporting expectations",
            "application guidance",
            "reporting expectations",
            "application guidance",
            "implementation guidance",
            "application review process",
            "eligibility guidance",
            "compliance guidance",
            "communications toolkit",
            "logo guidelines",
            "how to use fluxx"

        ]

        for patron in titulos_bloqueados:

            if patron in titulo_lower:

                print("DESCARTADA POR TITULO:", titulo)
                return None        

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
                print("POSITIVA:", palabra)

        palabras_negativas = [

            "guidance",

            "eligibility",

            "compliance",

            "reporting",

            "application review process",

            "review process",

            "toolkit",

            "logo guidelines",

            "grant management",

            "management & reporting",

            "how to use",

            "resources",

            "communications toolkit",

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
                print("NEGATIVA:", palabra)
 
        print("SCORE =", score)
        print("TITULO =", titulo)
        print("SCORE =", score)
        if score <=0:

            print(
                "DESCARTADA POR SCORE:",
                titulo
            )
            return
        palabras_fuertes = [

            "request for proposals",
            "rfp",

            "open call",

            "apply now",

            "call for proposals",

            "grant program",

            "grant competition",

            "fellowship program"
        ]
        for palabra in palabras_fuertes:

            if palabra in texto_control:
                score += 3
           

        print("META =", meta)
        print("DESCRIPCION =", descripcion)

        print("\n===================================")
        print("ORGANISMO:", organismo)
        print("URL:", url)
        print("TITULO:", titulo)
        print("DESCRIPCION:", descripcion)
        print("===================================\n")

   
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

        fecha_inicio, fecha_cierre, apertura_detectada = extraer_fechas(texto_completo)
        estadisticas["procesadas"] += 1

        estadisticas["procesadas"] += 1

        if fecha_inicio:
            estadisticas["apertura_con_fecha"] += 1

        elif apertura_detectada:
            estadisticas["apertura_sin_fecha"] += 1

        else:
            estadisticas["sin_apertura"] += 1

        if fecha_cierre:
            estadisticas["cierre_con_fecha"] += 1
        else:
            estadisticas["sin_cierre"] += 1

        print("FECHA INICIO =", fecha_inicio)
        print("FECHA CIERRE =", fecha_cierre)
        estado = determinar_estado(
            url,
            titulo + " " + texto_completo
        )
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