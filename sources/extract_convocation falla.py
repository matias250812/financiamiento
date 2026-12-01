import re


def extraer_fechas(texto):

    fechas = []

    # =========================
    # FORMATOS DE FECHA
    # =========================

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

    fecha_inicio = None
    fecha_cierre = None

    # =========================
    # PALABRAS CLAVE APERTURA
    # =========================

    palabras_inicio = [
        "applications open",
        "application opens",
        "open",
        "opens",
        "opening date",
        "call opens",
        "launch date",
        "start date",
        "program starts"
    ]

    # =========================
    # PALABRAS CLAVE CIERRE
    # =========================

    palabras_cierre = [
        "deadline",
        "application deadline",
        "submission deadline",
        "applications due",
        "due date",
        "proposal deadline",
        "closing date",
        "close",
        "closes"
    ]

    texto_lower = texto.lower()

    # =========================
    # DETECCION CONTEXTUAL
    # =========================

    for palabra in palabras_inicio:

        pos = texto_lower.find(palabra)

        if pos != -1:

            fragmento = texto[pos:pos + 200]

            fechas_fragmento = []

            fechas_fragmento.extend(
                re.findall(
                    patron_numerico,
                    fragmento,
                    flags=re.IGNORECASE
                )
            )

            fechas_fragmento.extend(
                re.findall(
                    patron_iso,
                    fragmento,
                    flags=re.IGNORECASE
                )
            )

            fechas_fragmento.extend(
                re.findall(
                    patron_mes_ingles_1,
                    fragmento,
                    flags=re.IGNORECASE
                )
            )

            fechas_fragmento.extend(
                re.findall(
                    patron_mes_ingles_2,
                    fragmento,
                    flags=re.IGNORECASE
                )
            )

            if fechas_fragmento:

                fecha_inicio = fechas_fragmento[0]

                print(
                    "MATCH INICIO:",
                    palabra,
                    "->",
                    fecha_inicio
                )

                break

    for palabra in palabras_cierre:

        pos = texto_lower.find(palabra)

        if pos != -1:

            fragmento = texto[pos:pos + 200]

            fechas_fragmento = []

            fechas_fragmento.extend(
                re.findall(
                    patron_numerico,
                    fragmento,
                    flags=re.IGNORECASE
                )
            )

            fechas_fragmento.extend(
                re.findall(
                    patron_iso,
                    fragmento,
                    flags=re.IGNORECASE
                )
            )

            fechas_fragmento.extend(
                re.findall(
                    patron_mes_ingles_1,
                    fragmento,
                    flags=re.IGNORECASE
                )
            )

            fechas_fragmento.extend(
                re.findall(
                    patron_mes_ingles_2,
                    fragmento,
                    flags=re.IGNORECASE
                )
            )

            if fechas_fragmento:

                fecha_cierre = fechas_fragmento[0]

                print(
                    "MATCH CIERRE:",
                    palabra,
                    "->",
                    fecha_cierre
                )

                break

    # =========================
    # FALLBACK
    # =========================

    if not fecha_inicio and len(fechas) >= 1:
        fecha_inicio = fechas[0]

    if not fecha_cierre and len(fechas) >= 2:
        fecha_cierre = fechas[1]

    print("FECHAS ENCONTRADAS:", fechas)
    print("FECHA INICIO =", fecha_inicio)
    print("FECHA CIERRE =", fecha_cierre)

    return fecha_inicio, fecha_cierre