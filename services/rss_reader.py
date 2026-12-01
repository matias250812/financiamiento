from services.ai_analyzer import analizar_convocatoria
from services.db_service import guardar_convocatoria, existe_convocatoria

from sources.rss_source import obtener_rss
from sources.web_scraper import obtener_web


def get_rss_entries():

    resultados = []

    entradas = []

    entradas.extend(obtener_rss())

    entradas.extend(obtener_web())

    for entry in entradas:

        if existe_convocatoria(entry["titulo"]):

            print("YA ANALIZADA:", entry["titulo"])

            continue

        texto = f"""
        TITULO:
        {entry["titulo"]}

        RESUMEN:
        {entry["summary"]}
        """

        analisis = analizar_convocatoria(texto)

        convocatoria = {

            "titulo": entry["titulo"],

            "link": entry["link"],

            "fecha": entry["fecha"],

            "analisis": analisis,

            "es_convocatoria": analisis.get("es_convocatoria"),

            "organismo": analisis.get("organismo"),

            "area": analisis.get("area")

        }

        if analisis.get("es_convocatoria") == "ERROR":

            # No se guarda: así se reintenta en la próxima captura.
            print("ERROR DE ANALISIS, SE REINTENTARA:", entry["titulo"])

            continue

        guardar_convocatoria(convocatoria)

        resultados.append(convocatoria)

    return resultados